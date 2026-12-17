from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Authentication Service")


class LoginRequest(BaseModel):
    username: str
    password: str


@app.get("/healthz")
def health():
    return {"service": "auth", "status": "ok"}


@app.post("/api/auth/login")
def login(request: LoginRequest):
    if not request.username.strip() or not request.password:
        raise HTTPException(status_code=400, detail="Username and password are required")
    return {"access_token": "demo-token-" + request.username, "token_type": "bearer", "demo_only": True}
