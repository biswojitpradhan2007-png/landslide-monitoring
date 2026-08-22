"""FastAPI application entry point."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from db import connect_to_mongo, close_mongo_connection
from routes import sensor_data, nodes, risk, alerts
from ml_service import get_ml_service

logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up...")
    await connect_to_mongo()
    ml_service = get_ml_service()
    logger.info(f"ML model loaded: {ml_service.model is not None}")
    yield
    logger.info("Shutting down...")
    await close_mongo_connection()

app = FastAPI(
    title="Landslide Monitoring System API",
    description="AI-based early warning and landslide risk monitoring",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sensor_data.router)
app.include_router(nodes.router)
app.include_router(risk.router)
app.include_router(alerts.router)

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "message": "Landslide Monitoring System API is running"}

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Landslide Monitoring System API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
