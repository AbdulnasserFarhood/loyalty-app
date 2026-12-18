from app.database import SessionLocal
from app.services.points import find_customer
from app.services.push import send_to_customer

db = SessionLocal()
customer = find_customer(db, phone="+96170878095")  # غيّره لرقمك

if customer is None:
    print("الزبون مش موجود")
else:
    sent = send_to_customer(db, customer.id, "تجربة", "هذا إشعار تجريبي من السيرفر 🎉")
    print("sent:", sent)

db.close()