from getpass import getpass

from app.database import SessionLocal
from app.models import Merchant
from app.services.staff import create_staff

db = SessionLocal()

merchant = db.query(Merchant).filter(Merchant.name == "صالون آخر لمسة").first()
if merchant is None:
    print("المحل مش موجود")
    db.close()
    raise SystemExit(1)

username = input("اسم المستخدم: ").strip()
full_name = input("الاسم الكامل: ").strip()
password = getpass("كلمة المرور (ما بتنعرض أثناء الكتابة): ")

try:
    create_staff(db, merchant.id, username, password, full_name)
    print("Created staff:", username)
except ValueError as e:
    print("خطأ:", e)
finally:
    db.close()