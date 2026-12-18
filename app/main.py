from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routers import auth, merchant, push, staff, wallet

app = FastAPI(title="Loyalty App")

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(wallet.router)
app.include_router(staff.router)
app.include_router(merchant.router)
app.include_router(push.router)


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/wallet")
def wallet_page():
    return FileResponse("static/wallet.html")


@app.get("/merchant")
def merchant_page():
    return FileResponse("static/merchant.html")


# لازم يكون بالجذر عشان يغطي كل الموقع
@app.get("/sw.js")
def service_worker():
    return FileResponse("static/sw.js", media_type="application/javascript")


@app.get("/api/health")
def health():
    return {"status": "ok"}