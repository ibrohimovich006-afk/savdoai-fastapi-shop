from fastapi import FastAPI
from app.core.database import Base, engine, test_connection
from app.models import Category, Product, Order

app = FastAPI(title="SavdoAI Shop")

Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "SavdoAI ishlayapti"}

@app.get("/db-test")
def db_test():
    test_connection()
    return {"message": "PostgreSQL ulandi"}
