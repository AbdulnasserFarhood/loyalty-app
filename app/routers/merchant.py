from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, MerchantCustomer, StaffUser
from app.routers.staff import current_staff
from app.services import points

router = APIRouter(prefix="/api/merchant", tags=["merchant"])


class Target(BaseModel):
    phone: Optional[str] = None
    card_code: Optional[str] = None


def _resolve(db: Session, body: Target) -> Customer:
    phone = body.phone.replace(" ", "") if body.phone else None
    customer = points.find_customer(db, phone=phone, card_code=body.card_code)
    if customer is None:
        raise HTTPException(404, "الزبون مش مسجّل بالنظام")
    return customer


def _summary(db: Session, merchant_id: int, customer: Customer) -> dict:
    link = (
        db.query(MerchantCustomer)
        .filter_by(merchant_id=merchant_id, customer_id=customer.id)
        .first()
    )
    balance = link.points_balance if link else 0
    return {
        "customer": {"phone": customer.phone},
        "points": balance,
        "visits": link.visit_count if link else 0,
        "goal": points.GOAL,
        "ready": balance >= points.GOAL,
    }


@router.post("/lookup")
def lookup(
    body: Target,
    staff: StaffUser = Depends(current_staff),
    db: Session = Depends(get_db),
):
    customer = _resolve(db, body)
    return _summary(db, staff.merchant_id, customer)


@router.post("/visit")
def visit(
    body: Target,
    staff: StaffUser = Depends(current_staff),
    db: Session = Depends(get_db),
):
    customer = _resolve(db, body)
    points.add_visit(db, staff.merchant_id, customer, cashier=f"staff:{staff.id}")
    return _summary(db, staff.merchant_id, customer)


@router.post("/redeem")
def redeem(
    body: Target,
    staff: StaffUser = Depends(current_staff),
    db: Session = Depends(get_db),
):
    customer = _resolve(db, body)
    points.redeem(db, staff.merchant_id, customer, cashier=f"staff:{staff.id}")
    return _summary(db, staff.merchant_id, customer)