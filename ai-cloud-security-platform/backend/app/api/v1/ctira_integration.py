"""
CTIRA Integration API Endpoints
Monitor CTIRA model and send threats for analysis
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.services.ctira_client import ctira_client


router = APIRouter()


# Request/Response Models
class ThreatAnalysisRequest(BaseModel):
    threat_description: str


class BatchThreatRequest(BaseModel):
    threats: List[str]


# Endpoints
@router.get("/health")
async def get_ctira_health():
    """
    Get CTIRA health status
    """
    health = await ctira_client.health_check()
    return health


@router.post("/analyze")
async def analyze_threat(request: ThreatAnalysisRequest):
    """
    Send threat to CTIRA for analysis
    
    - **threat_description**: The threat text to analyze
    
    Returns CTIRA's analysis including severity, IoCs, and recommendations
    """
    result = await ctira_client.analyze_threat(request.threat_description)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=f"CTIRA analysis failed: {result.get('error')}"
        )
    
    return result


@router.post("/analyze/batch")
async def batch_analyze_threats(request: BatchThreatRequest):
    """
    Analyze multiple threats in batch
    
    - **threats**: List of threat descriptions
    """
    if len(request.threats) > 50:
        raise HTTPException(
            status_code=400,
            detail="Maximum 50 threats per batch"
        )
    
    result = await ctira_client.batch_analyze(request.threats)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=f"Batch analysis failed: {result.get('error')}"
        )
    
    return result


@router.get("/metrics")
async def get_ctira_metrics():
    """
    Get CTIRA model performance metrics
    
    Returns metrics for monitoring CTIRA's health and performance
    """
    metrics = await ctira_client.get_model_metrics()
    
    if not metrics.get("success") and "error" in metrics:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch metrics: {metrics.get('error')}"
        )
    
    return metrics


@router.get("/drift")
async def get_drift_status():
    """
    Get CTIRA model drift status
    
    Analyzes recent predictions to detect model drift
    """
    drift_metrics = await ctira_client.calculate_drift_metrics()
    
    return {
        "model": "CTIRA-Llama-3.2-3B",
        "drift_metrics": drift_metrics,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/predictions")
async def get_prediction_history(limit: int = 100):
    """
    Get recent CTIRA predictions
    
    - **limit**: Number of recent predictions (max 500)
    """
    if limit > 500:
        limit = 500
    
    predictions = await ctira_client.get_prediction_history(limit=limit)
    
    return {
        "predictions": predictions,
        "count": len(predictions),
        "limit": limit
    }


@router.post("/drift/check")
async def trigger_drift_check(background_tasks: BackgroundTasks):
    """
    Trigger manual drift check for CTIRA model
    
    Runs drift detection in the background
    """
    async def run_drift_check():
        drift = await ctira_client.calculate_drift_metrics()
        print(f"Drift check completed: {drift}")
    
    background_tasks.add_task(run_drift_check)
    
    return {
        "message": "Drift check initiated",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat()
    }
