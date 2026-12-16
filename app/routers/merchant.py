from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Merchant, MerchantCustomer
from app.services import points

router = APIRouter(prefix="/api/merchant", tags=["merchant"])


def current_merchant(
    x_merchant_key: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> Merchant:
    if not x_merchant_key:
        raise HTTPException(401, "المفتاح مطلوب")
    merchant = db.query(Merchant).filter(Merchant.api_key == x_merchant_key).first()
    if merchant is None:
        raise HTTPException(401, "المفتاح غلط")
    return merchant


class Target(BaseModel):
    phone: Optional[str] = None
    card_code: Optional[str] = None


def _resolve(db: Session, body: Target):
    phone = body.phone.replace(" ", "") if body.phone else None
    customer = points.find_customer(db, phone=phone, card_code=body.card_code)
    if customer is None:
        raise HTTPException(404, "الزبون مش مسجّل بالنظام")
    return customer


def _summary(db: Session, merchant: Merchant, customer) -> dict:
    link = (
        db.query(MerchantCustomer)
        .filter_by(merchant_id=merchant.id, customer_id=customer.id)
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
    merchant: Merchant = Depends(current_merchant),
    db: Session = Depends(get_db),
):
    customer = _resolve(db, body)
    return _summary(db, merchant, customer)


@router.post("/visit")
def visit(
    body: Target,
    merchant: Merchant = Depends(current_merchant),
    db: Session = Depends(get_db),
):
    customer = _resolve(db, body)
    points.add_visit(db, merchant.id, customer, cashier=f"merchant:{merchant.id}")
    return _summary(db, merchant, customer)


@router.post("/redeem")
def redeem(
    body: Target,
    merchant: Merchant = Depends(current_merchant),
    db: Session = Depends(get_db),
):
    customer = _resolve(db, body)
    points.redeem(db, merchant.id, customer, cashier=f"merchant:{merchant.id}")
    return _summary(db, merchant, customer)