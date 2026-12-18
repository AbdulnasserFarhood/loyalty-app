from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, PushSubscription, StaffUser
from app.routers.staff import current_staff
from app.routers.wallet import current_customer
from app.services import push
from app.services.points import find_customer

router = APIRouter(prefix="/api/push", tags=["push"])


class Keys(BaseModel):
    p256dh: str
    auth: str


class SubscriptionIn(BaseModel):
    endpoint: str
    keys: Keys


class NotifyIn(BaseModel):
    phone: str
    title: str
    body: str


@router.get("/public-key")
def public_key():
    return {"key": push.VAPID_PUBLIC_KEY}


@router.post("/subscribe")
def subscribe(
    body: SubscriptionIn,
    customer: Customer = Depends(current_customer),
    db: Session = Depends(get_db),
):
    sub = db.query(PushSubscription).filter(PushSubscription.endpoint == body.endpoint).first()
    if sub is None:
        sub = PushSubscription(endpoint=body.endpoint)
        db.add(sub)

    sub.customer_id = customer.id
    sub.p256dh = body.keys.p256dh
    sub.auth = body.keys.auth
    db.commit()
    return {"ok": True}


@router.post("/notify")
def notify(
    body: NotifyIn,
    staff: StaffUser = Depends(current_staff),
    db: Session = Depends(get_db),
):
    customer = find_customer(db, phone=body.phone.replace(" ", ""))
    if customer is None:
        raise HTTPException(404, "الزبون مش مسجّل")
    sent = push.send_to_customer(db, customer.id, body.title, body.body)
    return {"sent": sent}