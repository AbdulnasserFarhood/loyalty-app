from datetime import datetime, timedelta, timezone

from app.database import SessionLocal
from app.models import MerchantCustomer, PointTransaction
from app.services.points import find_customer

PHONE = "+96170878095"  # الرقم اللي بدك تجرب عليه
TARGET_POINTS = 9        # بنضيف نقطة وحدة من لوحة الكاشير لتوصل 10

db = SessionLocal()
customer = find_customer(db, phone=PHONE)

if customer is None:
    print("الزبون مش موجود")
else:
    link = db.query(MerchantCustomer).filter_by(customer_id=customer.id).first()
    if link is None:
        print("الزبون مش مربوط بمحل")
    else:
        link.points_balance = TARGET_POINTS
        link.last_visit_at = datetime.now(timezone.utc) - timedelta(hours=1)
        db.commit()
        print(f"تم ضبط الرصيد على {TARGET_POINTS}. الحين سجّل زيارة واحدة.")

db.close()