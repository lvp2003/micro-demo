from fastapi import FastAPI, HTTPException

app = FastAPI(title="Flight Search Service")
flights = [
    {"id": "SW101", "origin": "SFO", "destination": "JFK", "departure": "2027-01-15T08:30:00Z", "price": 249, "currency": "USD"},
    {"id": "SW202", "origin": "SFO", "destination": "JFK", "departure": "2027-01-15T13:15:00Z", "price": 315, "currency": "USD"},
    {"id": "SW303", "origin": "LAX", "destination": "SEA", "departure": "2027-01-16T10:00:00Z", "price": 129, "currency": "USD"},
]


@app.get("/healthz")
def health():
    return {"service": "flight-search", "status": "ok"}


@app.get("/api/flights/search")
def search(origin: str = "", destination: str = ""):
    return [
        flight for flight in flights
        if (not origin or flight["origin"] == origin.upper())
        and (not destination or flight["destination"] == destination.upper())
    ]


@app.get("/api/flights/{flight_id}")
def get_flight(flight_id: str):
    flight = next((flight for flight in flights if flight["id"] == flight_id), None)
    if flight is None:
        raise HTTPException(status_code=404, detail="Flight not found")
    return flight
