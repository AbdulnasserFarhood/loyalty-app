import json
import os

from dotenv import load_dotenv
from pywebpush import WebPushException, webpush
from sqlalchemy.orm import Session

from app.models import PushSubscription

load_dotenv()

VAPID_PUBLIC_KEY = os.getenv("VAPID_PUBLIC_KEY")
VAPID_PRIVATE_KEY_FILE = os.getenv("VAPID_PRIVATE_KEY_FILE", "private_key.pem")
VAPID_SUBJECT = os.getenv("VAPID_SUBJECT", "mailto:test@example.com")


def send_to_customer(db: Session, customer_id: int, title: str, body: str) -> int:
    subs = db.query(PushSubscription).filter(PushSubscription.customer_id == customer_id).all()
    sent = 0

    for sub in subs:
        try:
            webpush(
                subscription_info={
                    "endpoint": sub.endpoint,
                    "keys": {"p256dh": sub.p256dh, "auth": sub.auth},
                },
                data=json.dumps({"title": title, "body": body}),
                vapid_private_key=VAPID_PRIVATE_KEY_FILE,
                vapid_claims={"sub": VAPID_SUBJECT},
            )
            sent += 1
        except WebPushException as e:
            status = getattr(e.response, "status_code", None)
            if status in (404, 410):  # الاشتراك انتهى أو الزبون ألغاه
                db.delete(sub)

    db.commit()
    return sent