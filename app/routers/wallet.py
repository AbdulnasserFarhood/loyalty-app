from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, MerchantCustomer
from app.services.sessions import get_customer_by_token

router = APIRouter(prefix="/api", tags=["wallet"])


def current_customer(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> Customer:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "لازم تسجّل دخول")
    token = authorization.removeprefix("Bearer ").strip()
    customer = get_customer_by_token(db, token)
    if customer is None:
        raise HTTPException(401, "انتهت الجلسة، سجّل دخول مرة ثانية")
    return customer


@router.get("/wallet")
def get_wallet(
    customer: Customer = Depends(current_customer),
    db: Session = Depends(get_db),
):
    link = (
        db.query(MerchantCustomer)
        .filter(MerchantCustomer.customer_id == customer.id)
        .first()
    )
    if link is None:
        return {"card": None}

    return {
        "card": {
            "merchant": {"name": link.merchant.name},
            "points": link.points_balance,
            "goal": 10,                 # TODO: لاحقاً من إعدادات التاجر
            "reward": "حلاقة مجانية",   # TODO: لاحقاً من إعدادات التاجر
            "visits": link.visit_count,
            "messages": [               # TODO: لاحقاً من جدول الرسائل
                {"id": 1, "title": "عرض الأسبوع", "body": "خصم 20% على تنظيف البشرة هالأسبوع."},
                {"id": 2, "title": "وحشتنا!", "body": "مرّ من عنّا، وعندك نقطتين بتقربك من المكافأة."},
            ],
        }
    }