from fastapi import FastAPI, HTTPException

app = FastAPI(title="Seat Inventory Service")
seats = {"SW101": 18, "SW202": 7, "SW303": 24}


@app.get("/healthz")
def health():
    return {"service": "inventory", "status": "ok"}


@app.get("/api/inventory/{flight_id}/seats")
def get_seats(flight_id: str):
    if flight_id not in seats:
        raise HTTPException(status_code=404, detail="Flight inventory not found")
    return {"flight_id": flight_id, "available_seats": seats[flight_id]}
