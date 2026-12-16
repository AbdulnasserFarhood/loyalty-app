from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import StaffUser
from app.services.staff import authenticate, create_session, get_staff_by_token

router = APIRouter(prefix="/api/staff", tags=["staff"])


class LoginIn(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = authenticate(db, body.username, body.password)
    if user is None:
        raise HTTPException(401, "اسم المستخدم أو كلمة المرور غلط")

    token = create_session(db, user.id)
    return {
        "token": token,
        "name": user.full_name or user.username,
        "merchant": user.merchant.name,
    }


def current_staff(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> StaffUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "لازم تسجّل دخول")
    token = authorization.removeprefix("Bearer ").strip()
    staff = get_staff_by_token(db, token)
    if staff is None:
        raise HTTPException(401, "انتهت الجلسة، سجّل دخول مرة ثانية")
    return staff