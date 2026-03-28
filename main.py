from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from app.core.config import settings

app = FastAPI(title="SavdoAI Shop")
app.add_middleware(SessionMiddleware, secret_key=settings.SESSION_SECRET)

@app.get("/")
def home():
    return {"message": "SavdoAI ishlayapti"}