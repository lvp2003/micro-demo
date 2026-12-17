from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Notification Service")
notifications = []


class NotificationRequest(BaseModel):
    user_id: str
    message: str
    channel: str = "email"


@app.get("/healthz")
def health():
    return {"service": "notifications", "status": "ok"}


@app.get("/api/notifications")
def list_notifications():
    return notifications


@app.post("/api/notifications", status_code=201)
def send_notification(request: NotificationRequest):
    notification = {"id": "NTF-" + uuid4().hex[:10].upper(), **request.model_dump(), "status": "QUEUED"}
    notifications.append(notification)
    return notification
