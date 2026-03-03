from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from routes.screening import router as screening_router
from models.db import init_db


app = FastAPI(title="Resume Screening App", version="1.0.0")

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(screening_router)


@app.on_event("startup")
def startup_event() -> None:
    init_db()
