from app.database import SessionLocal
from app.models import PointTransaction

db = SessionLocal()

rows = (
    db.query(PointTransaction)
    .order_by(PointTransaction.id.desc())
    .limit(20)
    .all()
)

print(f"{'id':<5}{'delta':<8}{'reason':<10}{'created_by':<15}created_at")
for r in rows:
    print(f"{r.id:<5}{r.delta:<8}{r.reason:<10}{str(r.created_by):<15}{r.created_at}")

db.close()