import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer
from app.services import otp
from app.services.sessions import create_session

router = APIRouter(prefix="/api/auth", tags=["auth"])

PHONE_RE = re.compile(r"^\+\d{8,15}$")


class PhoneIn(BaseModel):
    phone: str


class VerifyIn(BaseModel):
    phone: str
    code: str


def _check_phone(phone: str) -> str:
    phone = phone.replace(" ", "")
    if not PHONE_RE.match(phone):
        raise HTTPException(400, "الرقم لازم يكون بصيغة دولية مثل +96171000000")
    return phone


@router.post("/otp/request")
def request_code(body: PhoneIn, db: Session = Depends(get_db)):
    phone = _check_phone(body.phone)
    try:
        otp.request_otp(db, phone)
    except Exception:
        raise HTTPException(500, "تعذّر إرسال الكود")
    return {"sent": True}


@router.post("/otp/verify")
def verify_code(body: VerifyIn, db: Session = Depends(get_db)):
    phone = _check_phone(body.phone)
    if not otp.verify_otp(db, phone, body.code.strip()):
        raise HTTPException(401, "الكود غلط أو منتهي الصلاحية")

    customer = db.query(Customer).filter(Customer.phone == phone).first()
    if customer is None:
        customer = Customer(phone=phone)
        db.add(customer)
        db.commit()
        db.refresh(customer)

    token = create_session(db, customer.id)
    return {"token": token}