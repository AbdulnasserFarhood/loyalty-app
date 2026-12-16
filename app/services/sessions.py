import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models import AuthSession, Customer

SESSION_TTL = timedelta(days=30)


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(db: Session, customer_id: int) -> str:
    token = secrets.token_urlsafe(32)  # الـ token الخام بيروح للزبون مرة وحدة
    db.add(
        AuthSession(
            customer_id=customer_id,
            token_hash=_hash(token),  # بس الـ hash بيتخزن
            expires_at=datetime.now(timezone.utc) + SESSION_TTL,
        )
    )
    db.commit()
    return token


def get_customer_by_token(db: Session, token: str) -> Optional[Customer]:
    session = (
        db.query(AuthSession)
        .filter(AuthSession.token_hash == _hash(token))
        .first()
    )
    if session is None:
        return None

    expires = session.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > expires:
        return None

    return db.get(Customer, session.customer_id)