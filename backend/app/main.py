from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from contextlib import asynccontextmanager
import sys
import os

# Add parent directory to path for monitoring imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.api.routes import health, image_analysis, report_generation
from app.utils.logger import setup_logging

try:
    from monitoring.metrics import get_metrics
    metrics_available = True
except ImportError:
    metrics_available = False

setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    print("🚀 CT Efficiency Platform starting up...")
    yield
    print("🛑 CT Efficiency Platform shutting down...")

app = FastAPI(
    title="CT Efficiency Platform API",
    description="API for optimized CT scan report generation and analysis",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(image_analysis.router, prefix="/api/v1", tags=["Image Analysis"])
app.include_router(report_generation.router, prefix="/api/v1", tags=["Report Generation"])


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    if metrics_available:
        return get_metrics()
    return {"error": "Metrics not available"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)