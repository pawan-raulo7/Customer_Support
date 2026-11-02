
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Customer Support Voice API")


class CustomerMessage(BaseModel):
    message: str


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Customer Support Voice API"
    }


@app.post("/test-message")
def test_message(data: CustomerMessage):
    return {
        "received": True,
        "message": data.message
    }
