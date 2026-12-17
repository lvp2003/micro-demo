from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Loyalty Service")
points = {"demo-user": 120}


class PointsRequest(BaseModel):
    user_id: str
    points: int = Field(gt=0, le=100000)


@app.get("/healthz")
def health():
    return {"service": "loyalty", "status": "ok"}


@app.get("/api/loyalty/{user_id}/points")
def get_points(user_id: str):
    if user_id not in points:
        raise HTTPException(status_code=404, detail="Loyalty account not found")
    return {"user_id": user_id, "points": points[user_id]}


@app.post("/api/loyalty/points")
def add_points(request: PointsRequest):
    points[request.user_id] = points.get(request.user_id, 0) + request.points
    return {"user_id": request.user_id, "points": points[request.user_id]}
