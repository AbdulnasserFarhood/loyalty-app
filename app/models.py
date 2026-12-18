from datetime import datetime, timezone 
import secrets
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Merchant(Base):
    __tablename__ = "merchants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    api_key = Column(String(64), unique=True, nullable=False, default=lambda: secrets.token_urlsafe(24))
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    customers = relationship("MerchantCustomer", back_populates="merchant")


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, index=True, nullable=False)
    card_code = Column(String(64), unique=True, nullable=False, default=lambda: secrets.token_urlsafe(16))
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    merchants = relationship("MerchantCustomer", back_populates="customer")


class MerchantCustomer(Base):
    __tablename__ = "merchant_customers"
    __table_args__ = (
        UniqueConstraint("merchant_id", "customer_id", name="uq_merchant_customer"),
    )

    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(Integer, ForeignKey("merchants.id"), nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    points_balance = Column(Integer, default=0, nullable=False)
    visit_count = Column(Integer, default=0, nullable=False)
    last_visit_at = Column(DateTime(timezone=True), nullable=True)

    merchant = relationship("Merchant", back_populates="customers")
    customer = relationship("Customer", back_populates="merchants")
    transactions = relationship("PointTransaction", back_populates="merchant_customer")


class PointTransaction(Base):
    __tablename__ = "point_transactions"

    id = Column(Integer, primary_key=True, index=True)
    merchant_customer_id = Column(
        Integer, ForeignKey("merchant_customers.id"), nullable=False, index=True
    )
    delta = Column(Integer, nullable=False)
    reason = Column(String(20), nullable=False)  # visit | redeem | adjustment
    created_by = Column(String(120), nullable=True)  # معرّف الكاشير
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    merchant_customer = relationship("MerchantCustomer", back_populates="transactions")


class OtpRequest(Base):
    __tablename__ = "otp_requests"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), index=True, nullable=False)
    code_hash = Column(String(128), nullable=False)
    attempts = Column(Integer, default=0, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
 

class AuthSession(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    token_hash = Column(String(128), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class StaffUser(Base):
    __tablename__ = "staff_users"

    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(Integer, ForeignKey("merchants.id"), nullable=False, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    full_name = Column(String(120), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    merchant = relationship("Merchant")


class StaffSession(Base):
    __tablename__ = "staff_sessions"

    id = Column(Integer, primary_key=True, index=True)
    staff_id = Column(Integer, ForeignKey("staff_users.id"), nullable=False, index=True)
    token_hash = Column(String(128), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class PushSubscription(Base):
    __tablename__ = "push_subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    endpoint = Column(String(512), unique=True, nullable=False)
    p256dh = Column(String(256), nullable=False)
    auth = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)