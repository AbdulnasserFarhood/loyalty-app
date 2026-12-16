from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routers import auth, merchant, staff, wallet

app = FastAPI(title="Loyalty App")

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(wallet.router)
app.include_router(staff.router)
app.include_router(merchant.router)


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/wallet")
def wallet_page():
    return FileResponse("static/wallet.html")


@app.get("/merchant")
def merchant_page():
    return FileResponse("static/merchant.html")


@app.get("/api/health")
def health():
    return {"status": "ok"}