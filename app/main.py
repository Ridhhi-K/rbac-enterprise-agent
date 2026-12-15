from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.core.middleware import RequestLoggingMiddleware
from app.routers import chat 
from app.api import auth

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up the application...")
    # Perform any startup tasks here (e.g., database connections, cache initialization)
    yield
    logger.info("Shutting down the application...")
    # Perform any cleanup tasks here (e.g., closing database connections, flushing caches)


app = FastAPI(title="app", lifespan=lifespan)

app.add_middleware(RequestLoggingMiddleware)
app.include_router(auth.router)
app.include_router(chat.router)


@app.get("/health")
def health_check():
    logger.info("Health check endpoint called.")
    return {"status": "ok"}
