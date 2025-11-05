"""
Drift Detection API Endpoints
Monitor ML models for data, concept, and prediction drift
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List
import pandas as pd
import io

from app.services.drift_detector import drift_detector


router = APIRouter()


# Request/Response Models
class DriftCheckRequest(BaseModel):
    model_name: str
    reference_data_path: Optional[str] = None
    current_data_path: Optional[str] = None


@router.get("/status")
async def get_drift_status():
    """
    Get overall drift status across all models
    """
    status = await drift_detector.check_all_models()
    return status


@router.get("/models/{model_name}/history")
async def get_model_drift_history(model_name: str, limit: int = 50):
    """
    Get drift detection history for a specific model
    
    - **model_name**: Name of the model
    - **limit**: Number of recent records (max 100)
    """
    if limit > 100:
        limit = 100
    
    history = await drift_detector.get_drift_history(model_name, limit)
    
    return {
        "model_name": model_name,
        "history": history,
        "count": len(history)
    }


@router.post("/check")
async def check_drift(
    model_name: str,
    reference_file: UploadFile = File(...),
    current_file: UploadFile = File(...)
):
    """
    Check drift between reference and current data
    
    - **model_name**: Name of the model to check
    - **reference_file**: CSV file with reference/training data
    - **current_file**: CSV file with current/production data
    
    Returns drift detection results
    """
    try:
        # Read CSV files
        ref_content = await reference_file.read()
        curr_content = await current_file.read()
        
        reference_data = pd.read_csv(io.BytesIO(ref_content))
        current_data = pd.read_csv(io.BytesIO(curr_content))
        
        # Detect drift
        result = await drift_detector.detect_drift(
            model_name=model_name,
            reference_data=reference_data,
            current_data=current_data
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Drift check failed: {str(e)}"
        )


@router.get("/models/{model_name}/latest")
async def get_latest_drift(model_name: str):
    """
    Get the most recent drift detection result for a model
    
    - **model_name**: Name of the model
    """
    history = await drift_detector.get_drift_history(model_name, limit=1)
    
    if not history:
        raise HTTPException(
            status_code=404,
            detail=f"No drift data found for model: {model_name}"
        )
    
    return history[0]


@router.post("/models/{model_name}/alert-config")
async def configure_drift_alerts(
    model_name: str,
    threshold: float = 0.3,
    notify_email: Optional[str] = None
):
    """
    Configure drift alert settings for a model
    
    - **model_name**: Name of the model
    - **threshold**: Drift score threshold for alerts (0.0 - 1.0)
    - **notify_email**: Email for drift alerts (optional)
    """
    # This would store alert configuration in database
    # For now, return configuration
    return {
        "model_name": model_name,
        "threshold": threshold,
        "notify_email": notify_email,
        "alert_enabled": True,
        "message": "Alert configuration updated"
    }
