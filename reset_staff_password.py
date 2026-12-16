from getpass import getpass

from app.database import SessionLocal
from app.models import StaffUser
from app.services.staff import hash_password

db = SessionLocal()

username = input("اسم المستخدم: ").strip().lower()
user = db.query(StaffUser).filter(StaffUser.username == username).first()

if user is None:
    print("المستخدم مش موجود")
else:
    password = getpass("كلمة المرور الجديدة (ما بتنعرض): ")
    if len(password) < 6:
        print("لازم تكون 6 أحرف أو أكثر")
    else:
        user.password_hash = hash_password(password)
        db.commit()
        print("تم تغيير كلمة المرور لـ", username)

db.close()