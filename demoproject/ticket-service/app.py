from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Ticket Service")
tickets = {}


class TicketRequest(BaseModel):
    booking_id: str
    passenger_name: str
    flight_id: str


@app.get("/healthz")
def health():
    return {"service": "tickets", "status": "ok"}


@app.post("/api/tickets", status_code=201)
def issue_ticket(request: TicketRequest):
    ticket = {"id": "TKT-" + uuid4().hex[:10].upper(), **request.model_dump(), "status": "ISSUED"}
    tickets[ticket["id"]] = ticket
    return ticket


@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: str):
    if ticket_id not in tickets:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return tickets[ticket_id]
