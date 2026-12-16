from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models import Customer, MerchantCustomer, PointTransaction

GOAL = 10                              # عدد النقاط المطلوبة للمكافأة
VISIT_COOLDOWN = timedelta(minutes=10)  # أقل مدة بين زيارتين للزبون نفسه


def _as_utc(dt):
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def find_customer(db: Session, phone: Optional[str] = None, card_code: Optional[str] = None) -> Optional[Customer]:
    if card_code:
        return db.query(Customer).filter(Customer.card_code == card_code).first()
    if phone:
        return db.query(Customer).filter(Customer.phone == phone).first()
    return None


def _get_link(db: Session, merchant_id: int, customer_id: int) -> Optional[MerchantCustomer]:
    return (
        db.query(MerchantCustomer)
        .filter_by(merchant_id=merchant_id, customer_id=customer_id)
        .first()
    )


def add_visit(db: Session, merchant_id: int, customer: Customer, cashier: str) -> None:
    link = _get_link(db, merchant_id, customer.id)
    if link is None:
        link = MerchantCustomer(
            merchant_id=merchant_id,
            customer_id=customer.id,
            points_balance=0,
            visit_count=0,
        )
        db.add(link)
        db.flush()

    now = datetime.now(timezone.utc)
    last = _as_utc(link.last_visit_at)
    if last and now - last < VISIT_COOLDOWN:
        raise HTTPException(429, "الزبون مسجّل زيارة قبل قليل")

    link.points_balance += 1
    link.visit_count += 1
    link.last_visit_at = now
    db.add(
        PointTransaction(
            merchant_customer_id=link.id,
            delta=1,
            reason="visit",
            created_by=cashier,
        )
    )
    db.commit()


def redeem(db: Session, merchant_id: int, customer: Customer, cashier: str) -> None:
    link = _get_link(db, merchant_id, customer.id)
    if link is None or link.points_balance < GOAL:
        raise HTTPException(400, "الزبون ما وصل للمكافأة بعد")

    # تحديث شرطي: ينجح بس إذا الرصيد لسا كافي (يمنع الصرف مرتين بنفس الوقت)
    result = db.execute(
        update(MerchantCustomer)
        .where(MerchantCustomer.id == link.id, MerchantCustomer.points_balance >= GOAL)
        .values(points_balance=MerchantCustomer.points_balance - GOAL)
    )
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(409, "صار تعديل على الرصيد، حاول مرة ثانية")

    db.add(
        PointTransaction(
            merchant_customer_id=link.id,
            delta=-GOAL,
            reason="redeem",
            created_by=cashier,
        )
    )
    db.commit()