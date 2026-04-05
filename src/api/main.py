import sys
import os
import logging
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

# Import routers
from src.api.routes import query, upload, review, contracts, history, health, report

# Add src to sys.path for agent import
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

app = FastAPI(title="Legal AI Co-Pilot API")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("legal_ai_copilot_api")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import shared dependency (breaks circular import)
from src.api.dependencies import get_agent
import src.api.dependencies as deps

@app.on_event("startup")
async def startup_event():
    """
    Initializes the LegalAgent singleton on app startup.
    Logs errors if dependencies are unavailable but does not crash the server.
    """
    try:
        from legalagent import LegalAgent
        deps.agent_instance = LegalAgent()
        logger.info("LegalAgent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        deps.agent_instance = None

# Include routers
app.include_router(query.router, prefix="/api")
app.include_router(upload.router, prefix="/api")
app.include_router(review.router, prefix="/api")
app.include_router(report.router, prefix="/api")
app.include_router(contracts.router, prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(health.router, prefix="/api")

# Global error handler for unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc) or "Internal server error"}
    )

# Log all requests and responses
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response
