from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["wallet"])


@router.get("/wallet")
def get_wallet():
    # بيانات وهمية للتطوير فقط، رح نستبدلها بالزبون الفعلي بعد تسجيل الدخول
    return {
        "merchant": {"name": "صالون آخر لمسة"},
        "points": 6,
        "goal": 10,
        "reward": "حلاقة مجانية",
        "visits": 6,
        "last_visit_at": "2026-12-01",
        "messages": [
            {"id": 1, "title": "عرض الأسبوع", "body": "خصم 20% على تنظيف البشرة هالأسبوع."},
            {"id": 2, "title": "وحشتنا!", "body": "مرّ من عنّا، وعندك نقطتين بتقربك من المكافأة."},
        ],
    }