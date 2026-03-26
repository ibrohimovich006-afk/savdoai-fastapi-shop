from fastapi import FastAPI

app = FastAPI(title="SavdoAI Shop")

@app.get("/")
def home():
    return {"message": "SavdoAI ishlayapti"}