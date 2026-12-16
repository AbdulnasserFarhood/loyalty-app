import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models import StaffSession, StaffUser

SESSION_TTL = timedelta(hours=12)  # مدة الوردية
PBKDF2_ROUNDS = 200_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ROUNDS)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$")
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), PBKDF2_ROUNDS
    )
    return hmac.compare_digest(digest.hex(), digest_hex)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def create_staff(
    db: Session,
    merchant_id: int,
    username: str,
    password: str,
    full_name: Optional[str] = None,
) -> StaffUser:
    username = username.strip().lower()
    if db.query(StaffUser).filter(StaffUser.username == username).first():
        raise ValueError("اسم المستخدم موجود")

    user = StaffUser(
        merchant_id=merchant_id,
        username=username,
        password_hash=hash_password(password),
        full_name=full_name or None,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, username: str, password: str) -> Optional[StaffUser]:
    user = db.query(StaffUser).filter(StaffUser.username == username.strip().lower()).first()
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_session(db: Session, staff_id: int) -> str:
    token = secrets.token_urlsafe(32)
    db.add(
        StaffSession(
            staff_id=staff_id,
            token_hash=_hash_token(token),
            expires_at=datetime.now(timezone.utc) + SESSION_TTL,
        )
    )
    db.commit()
    return token


def get_staff_by_token(db: Session, token: str) -> Optional[StaffUser]:
    session = (
        db.query(StaffSession)
        .filter(StaffSession.token_hash == _hash_token(token))
        .first()
    )
    if session is None:
        return None
    if datetime.now(timezone.utc) > _as_utc(session.expires_at):
        return None

    user = db.get(StaffUser, session.staff_id)
    if user is None or not user.is_active:
        return None
    return user