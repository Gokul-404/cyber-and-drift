"""
Model Management API Endpoints
Upload, train, and manage user models with auto-retraining
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.services.model_manager import model_manager


router = APIRouter()


# Request/Response Models
class ModelUploadRequest(BaseModel):
    model_name: str
    description: Optional[str] = ""
    user_id: str = "default"


class ModelTrainingRequest(BaseModel):
    model_name: str
    training_config: Dict[str, Any] = {}
    user_id: str = "default"


class DriftCheckRequest(BaseModel):
    model_id: str


@router.post("/upload")
async def upload_model(
    background_tasks: BackgroundTasks,
    model_file: UploadFile = File(...),
    model_name: str = Form(...),
    description: str = Form(""),
    user_id: str = Form("default")
):
    """
    Upload a new model file
    
    - **model_file**: Model file (.pkl, .h5, .pt, .onnx, .joblib)
    - **model_name**: Name for the model
    - **description**: Optional description
    - **user_id**: User identifier
    
    Returns model ID and upload status
    """
    try:
        # Read file content
        file_content = await model_file.read()
        
        # Upload model
        result = await model_manager.upload_model(
            model_file=file_content,
            filename=model_file.filename,
            model_name=model_name,
            description=description,
            user_id=user_id
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {
            "success": True,
            "model_id": result["model_id"],
            "message": f"Model '{model_name}' uploaded successfully",
            "model_info": result["model_info"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/train")
async def train_model(
    background_tasks: BackgroundTasks,
    training_data: UploadFile = File(...),
    model_name: str = Form(...),
    training_config: str = Form("{}"),
    user_id: str = Form("default")
):
    """
    Train a new model with provided data
    
    - **training_data**: CSV file with training data
    - **model_name**: Name for the new model
    - **training_config**: JSON string with training parameters
    - **user_id**: User identifier
    
    Returns training job ID and status
    """
    try:
        # Read training data
        data_content = await training_data.read()
        
        # Parse training config
        import json
        config = json.loads(training_config) if training_config else {}
        
        # Start training
        result = await model_manager.train_model(
            model_name=model_name,
            training_data=data_content,
            training_config=config,
            user_id=user_id
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {
            "success": True,
            "job_id": result["job_id"],
            "message": f"Training started for model '{model_name}'",
            "status": "training"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@router.get("/")
async def get_models(user_id: str = "default"):
    """
    Get all models for a user
    
    - **user_id**: User identifier
    
    Returns list of user's models
    """
    try:
        models = await model_manager.get_models(user_id=user_id)
        
        return {
            "success": True,
            "models": models,
            "count": len(models),
            "user_id": user_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get models: {str(e)}")


@router.get("/{model_id}")
async def get_model_details(model_id: str):
    """
    Get detailed information about a specific model
    
    - **model_id**: Model identifier
    
    Returns model details and status
    """
    try:
        # Get model from registry
        registry_file = model_manager.registry_dir / f"{model_id}.json"
        
        if not registry_file.exists():
            raise HTTPException(status_code=404, detail="Model not found")
        
        import json
        with open(registry_file, 'r') as f:
            model_info = json.load(f)
        
        return {
            "success": True,
            "model_info": model_info
        }
        
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Model not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model details: {str(e)}")


@router.post("/{model_id}/check-drift")
async def check_model_drift(model_id: str):
    """
    Check drift for a specific model and trigger retraining if needed
    
    - **model_id**: Model identifier
    
    Returns drift analysis and retraining status
    """
    try:
        result = await model_manager.check_drift_and_retrain(model_id)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {
            "success": True,
            "drift_detected": result["drift_detected"],
            "drift_score": result["drift_score"],
            "threshold": result["threshold"],
            "retraining_triggered": result.get("retraining_triggered", False),
            "retrain_job_id": result.get("retrain_job_id"),
            "message": result["message"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Drift check failed: {str(e)}")


@router.get("/training/jobs")
async def get_training_jobs(user_id: str = "default"):
    """
    Get training jobs for a user
    
    - **user_id**: User identifier
    
    Returns list of training jobs with status
    """
    try:
        jobs = await model_manager.get_training_jobs(user_id=user_id)
        
        return {
            "success": True,
            "jobs": jobs,
            "count": len(jobs),
            "user_id": user_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get training jobs: {str(e)}")


@router.get("/training/jobs/{job_id}")
async def get_training_job_details(job_id: str):
    """
    Get details of a specific training job
    
    - **job_id**: Training job identifier
    
    Returns job details and progress
    """
    try:
        # This would typically fetch from Supabase
        # For now, return placeholder
        return {
            "success": True,
            "job_id": job_id,
            "status": "training",
            "progress": 75,
            "message": "Job details retrieval not fully implemented"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get job details: {str(e)}")


@router.post("/batch-check-drift")
async def batch_check_drift(
    model_ids: List[str],
    user_id: str = "default"
):
    """
    Check drift for multiple models
    
    - **model_ids**: List of model identifiers
    - **user_id**: User identifier
    
    Returns drift results for all models
    """
    try:
        results = []
        
        for model_id in model_ids:
            result = await model_manager.check_drift_and_retrain(model_id)
            results.append({
                "model_id": model_id,
                "success": result["success"],
                "drift_detected": result.get("drift_detected", False),
                "drift_score": result.get("drift_score", 0),
                "retraining_triggered": result.get("retraining_triggered", False),
                "message": result.get("message", "")
            })
        
        return {
            "success": True,
            "results": results,
            "total_checked": len(model_ids),
            "drift_detected_count": sum(1 for r in results if r["drift_detected"]),
            "retraining_triggered_count": sum(1 for r in results if r["retraining_triggered"])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch drift check failed: {str(e)}")


@router.get("/status/summary")
async def get_model_status_summary(user_id: str = "default"):
    """
    Get summary of model management system status
    
    - **user_id**: User identifier
    
    Returns overall status and statistics
    """
    try:
        models = await model_manager.get_models(user_id=user_id)
        jobs = await model_manager.get_training_jobs(user_id=user_id)
        
        # Calculate statistics
        total_models = len(models)
        active_models = sum(1 for m in models if m.get("status") in ["uploaded", "trained"])
        monitoring_enabled = sum(1 for m in models if m.get("drift_monitoring", False))
        auto_retrain_enabled = sum(1 for m in models if m.get("auto_retrain", False))
        
        active_jobs = sum(1 for j in jobs if j.get("status") in ["training", "retraining"])
        completed_jobs = sum(1 for j in jobs if j.get("status") == "completed")
        
        return {
            "success": True,
            "summary": {
                "total_models": total_models,
                "active_models": active_models,
                "monitoring_enabled": monitoring_enabled,
                "auto_retrain_enabled": auto_retrain_enabled,
                "active_training_jobs": active_jobs,
                "completed_training_jobs": completed_jobs,
                "auto_retrain_system": model_manager.auto_retrain_enabled,
                "drift_threshold": model_manager.drift_threshold
            },
            "user_id": user_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get status summary: {str(e)}")

