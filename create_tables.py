from app.database import engine, Base
import app.models  # noqa: F401  (عشان تنسجل الجداول)

Base.metadata.create_all(bind=engine)
print("Tables created")