from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Passenger Service")
users = {"demo-user": {"id": "demo-user", "name": "Demo Passenger", "email": "demo@example.com"}}


class UserInput(BaseModel):
    id: str
    name: str
    email: str


@app.get("/healthz")
def health():
    return {"service": "users", "status": "ok"}


@app.get("/api/users")
def list_users():
    return list(users.values())


@app.get("/api/users/{user_id}")
def get_user(user_id: str):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="Passenger not found")
    return users[user_id]


@app.post("/api/users", status_code=201)
def create_user(user: UserInput):
    users[user.id] = user.model_dump()
    return users[user.id]
