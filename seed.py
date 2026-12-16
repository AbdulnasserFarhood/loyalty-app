from datetime import datetime, timedelta, timezone

from app.database import SessionLocal
from app.models import Customer, Merchant, MerchantCustomer, PointTransaction

PHONE = "+96171000000"  # غيّره لرقمك إذا بدك

db = SessionLocal()

merchant = db.query(Merchant).filter(Merchant.name == "صالون آخر لمسة").first()
if merchant is None:
    merchant = Merchant(name="صالون آخر لمسة")
    db.add(merchant)
    db.commit()
    db.refresh(merchant)

customer = db.query(Customer).filter(Customer.phone == PHONE).first()
if customer is None:
    customer = Customer(phone=PHONE)
    db.add(customer)
    db.commit()
    db.refresh(customer)

link = (
    db.query(MerchantCustomer)
    .filter_by(merchant_id=merchant.id, customer_id=customer.id)
    .first()
)
if link is None:
    link = MerchantCustomer(
        merchant_id=merchant.id,
        customer_id=customer.id,
        points_balance=6,
        visit_count=6,
        last_visit_at=datetime.now(timezone.utc) - timedelta(hours=1),
    )
    db.add(link)
    db.flush()
    for _ in range(6):
        db.add(PointTransaction(merchant_customer_id=link.id, delta=1, reason="visit", created_by="seed"))
    db.commit()

print("Seeded", PHONE)
print("MERCHANT KEY:", merchant.api_key)
print("CARD CODE:", customer.card_code)
db.close()