"""
AI-Powered Cloud Threat & Drift Monitor
Main FastAPI Application
"""
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
import pandas as pd
import io

from app.core.config import settings
from app.core.supabase_client import supabase_client
from app.api.v1 import router as api_router
from app.services.drift_detector import drift_detector


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    print("🚀 Starting AI Cloud Security Platform...")
    print(f"📊 Drift Detection: {settings.ENABLE_DRIFT_DETECTION}")
    print(f"🛡️  Threat Prevention: {settings.ENABLE_THREAT_PREVENTION}")
    print(f"🤖 CTIRA Integration: {settings.ENABLE_CTIRA_INTEGRATION}")
    
    # Initialize Supabase connection
    await supabase_client.test_connection()
    
    yield
    
    # Shutdown
    print("👋 Shutting down AI Cloud Security Platform...")


# Initialize FastAPI app
app = FastAPI(
    title="AI Cloud Threat & Drift Monitor",
    description="Real-time drift detection and threat prevention platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "AI Cloud Threat & Drift Monitor",
        "version": "1.0.0",
        "status": "operational",
        "features": {
            "drift_detection": settings.ENABLE_DRIFT_DETECTION,
            "threat_detection": True,
            "threat_prevention": settings.ENABLE_THREAT_PREVENTION,
            "ctira_integration": settings.ENABLE_CTIRA_INTEGRATION,
            "user_model_training": True,
            "multi_cloud": True,
            "xai": True,
            "ai_assistant": True
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    supabase_status = await supabase_client.check_health()
    
    return {
        "status": "healthy",
        "supabase": supabase_status,
        "services": {
            "drift_detector": "active",
            "threat_detector": "active",
            "prevention_engine": "active" if settings.ENABLE_THREAT_PREVENTION else "disabled"
        }
    }


# Test endpoint for drift detection
@app.post("/test-drift")
async def test_drift_detection(
    reference_file: UploadFile = File(...),
    current_file: UploadFile = File(...)
):
    """Test endpoint for drift detection"""
    try:
        # Read CSV files
        ref_content = await reference_file.read()
        curr_content = await current_file.read()
        
        reference_data = pd.read_csv(io.BytesIO(ref_content))
        current_data = pd.read_csv(io.BytesIO(curr_content))
        
        # Detect drift
        result = await drift_detector.detect_drift(
            model_name="TestModel",
            reference_data=reference_data,
            current_data=current_data
        )
        
        return result
        
    except Exception as e:
        return {"error": str(e), "drift_detected": False}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )