from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Booking Service")
bookings = {}


class BookingRequest(BaseModel):
    user_id: str
    flight_id: str
    passenger_name: str


@app.get("/healthz")
def health():
    return {"service": "booking", "status": "ok"}


@app.post("/api/bookings", status_code=201)
def create_booking(request: BookingRequest):
    booking = {"id": "BK-" + uuid4().hex[:10].upper(), **request.model_dump(), "status": "CONFIRMED"}
    bookings[booking["id"]] = booking
    return booking


@app.get("/api/bookings")
def list_bookings():
    return list(bookings.values())


@app.get("/api/bookings/{booking_id}")
def get_booking(booking_id: str):
    if booking_id not in bookings:
        raise HTTPException(status_code=404, detail="Booking not found in this prototype instance")
    return bookings[booking_id]
