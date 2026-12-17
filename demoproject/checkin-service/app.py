from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Check-in Service")
checkins = {}


class CheckinRequest(BaseModel):
    booking_id: str
    passenger_name: str


@app.get("/healthz")
def health():
    return {"service": "checkin", "status": "ok"}


@app.post("/api/checkin", status_code=201)
def checkin(request: CheckinRequest):
    checkin_record = {
        "id": "CI-" + uuid4().hex[:10].upper(),
        **request.model_dump(),
        "status": "CHECKED_IN",
        "boarding_group": "B",
    }
    checkins[request.booking_id] = checkin_record
    return checkin_record


@app.get("/api/checkin/{booking_id}")
def get_checkin(booking_id: str):
    if booking_id not in checkins:
        raise HTTPException(status_code=404, detail="Check-in not found")
    return checkins[booking_id]
