
from fastapi import FastAPI, Depends
from app.auth import get_authenticated_user
from app.routes import router as resource_router
from app.whatsapp import router as whatsapp_router

app = FastAPI(
    title="EduVault API",
    description="Academic Knowledge Platform for Engineering Students",
    version="1.0.0"
)

app.include_router(resource_router)
app.include_router(whatsapp_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to EduVault!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "EduVault"
    }


@app.get("/api/me")
def get_my_profile(user: dict = Depends(get_authenticated_user)):
    return {
        "message": "Authentication successful",
        "user_id": user["id"]
    }
