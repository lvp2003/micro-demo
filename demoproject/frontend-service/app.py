from fastapi import FastAPI
from fastapi.responses import FileResponse

app = FastAPI(title="Flight Booking Frontend")


@app.get("/healthz")
def health():
    return {"service": "frontend", "status": "ok"}


@app.get("/")
def index():
    return FileResponse("index.html")
