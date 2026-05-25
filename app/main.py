import logging

from fastapi import FastAPI
from sqlalchemy.exc import SQLAlchemyError

from app.database import Base, engine
from app.routers import auth

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Job Portal — Auth API", version="1.0.0")


@app.on_event("startup")
def on_startup():
    # Create tables if they don't exist. If the DB is unreachable at boot we log
    # and continue, so the app still starts and returns 503s rather than crashing.
    try:
        Base.metadata.create_all(bind=engine)
    except SQLAlchemyError as exc:
        logger.warning("Could not initialise database tables at startup: %s", exc)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


app.include_router(auth.router)
