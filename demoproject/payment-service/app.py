from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Mock Payment Service")
payments = []


class PaymentRequest(BaseModel):
    booking_id: str
    amount: float = Field(gt=0)
    currency: str = "USD"


@app.get("/healthz")
def health():
    return {"service": "payments", "status": "ok"}


@app.post("/api/payments", status_code=201)
def pay(request: PaymentRequest):
    payment = {
        "id": "PAY-" + uuid4().hex[:10].upper(),
        **request.model_dump(),
        "status": "AUTHORIZED",
        "demo_only": True,
    }
    payments.append(payment)
    return payment
