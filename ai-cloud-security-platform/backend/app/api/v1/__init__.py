"""
Main API v1 router
"""
from fastapi import APIRouter

# Import sub-routers
from app.api.v1.drift_detection import router as drift_router
from app.api.v1.ctira_integration import router as ctira_router
from app.api.v1.threat_detection import router as threat_router
from app.api.v1.threat_prevention import router as prevention_router
from app.api.v1.model_management import router as model_router

router = APIRouter()

# Include sub-routers
router.include_router(drift_router, prefix="/drift", tags=["Drift Detection"])
router.include_router(ctira_router, prefix="/ctira", tags=["CTIRA Integration"])
router.include_router(threat_router, prefix="/threats", tags=["Threat Detection"])
router.include_router(prevention_router, prefix="/prevention", tags=["Threat Prevention"])
router.include_router(model_router, prefix="/models", tags=["Model Management"])


@router.get("/ping")
async def ping():
    """Test endpoint"""
    return {"status": "pong", "message": "API v1 is running"}
