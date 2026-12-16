import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models import OtpRequest
from app.services.sms import send_code

OTP_TTL = timedelta(minutes=5)
MAX_ATTEMPTS = 5
OTP_SECRET = os.getenv("OTP_SECRET", "dev-only-secret-change-me")


def _hash_code(phone: str, code: str) -> str:
    message = f"{phone}:{code}".encode()
    return hmac.new(OTP_SECRET.encode(), message, hashlib.sha256).hexdigest()


def _as_utc(dt: datetime) -> datetime:
    # SQLite بيرجّع التاريخ بدون timezone
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def request_otp(db: Session, phone: str) -> None:
    code = f"{secrets.randbelow(1_000_000):06d}"
    now = datetime.now(timezone.utc)

    # كل طلب جديد بيلغي الكود القديم
    db.query(OtpRequest).filter(OtpRequest.phone == phone).delete()
    db.add(
        OtpRequest(
            phone=phone,
            code_hash=_hash_code(phone, code),
            attempts=0,
            expires_at=now + OTP_TTL,
        )
    )

    send_code(phone, code)  # إذا فشل، ما بيتحفظ شي
    db.commit()


def verify_otp(db: Session, phone: str, code: str) -> bool:
    otp = (
        db.query(OtpRequest)
        .filter(OtpRequest.phone == phone)
        .order_by(OtpRequest.id.desc())
        .first()
    )
    if otp is None:
        return False

    now = datetime.now(timezone.utc)
    if now > _as_utc(otp.expires_at) or otp.attempts >= MAX_ATTEMPTS:
        return False

    otp.attempts += 1

    if hmac.compare_digest(otp.code_hash, _hash_code(phone, code)):
        db.delete(otp)  # الكود يُستخدم مرة وحدة
        db.commit()
        return True

    db.commit()
    return False