"""
Model Management Service
Handles user model upload, training, and auto-retraining
"""
import os
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import joblib
import pandas as pd
from pathlib import Path

from app.core.supabase_client import supabase_client
from app.services.drift_detector import drift_detector


class ModelManager:
    def __init__(self):
        self.models_dir = Path("./data/user_models")
        self.training_dir = Path("./data/training_data")
        self.registry_dir = Path("./data/model_registry")
        
        # Create directories if they don't exist
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.training_dir.mkdir(parents=True, exist_ok=True)
        self.registry_dir.mkdir(parents=True, exist_ok=True)
        
        # Supported model formats
        self.supported_formats = ['.pkl', '.h5', '.pt', '.onnx', '.joblib']
        
        # Auto-retrain settings
        self.auto_retrain_enabled = True
        self.drift_threshold = 0.3  # Retrain if drift > 30%
    
    async def upload_model(
        self, 
        model_file: bytes, 
        filename: str, 
        model_name: str,
        description: str = "",
        user_id: str = "default"
    ) -> Dict[str, Any]:
        """Upload and register a new model"""
        try:
            # Validate file format
            file_ext = Path(filename).suffix.lower()
            if file_ext not in self.supported_formats:
                raise ValueError(f"Unsupported format: {file_ext}")
            
            # Generate unique model ID
            model_id = f"{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Save model file
            model_path = self.models_dir / f"{model_id}{file_ext}"
            with open(model_path, 'wb') as f:
                f.write(model_file)
            
            # Create model metadata
            model_info = {
                "model_id": model_id,
                "model_name": model_name,
                "filename": filename,
                "file_path": str(model_path),
                "file_size": len(model_file),
                "format": file_ext,
                "description": description,
                "user_id": user_id,
                "uploaded_at": datetime.utcnow().isoformat(),
                "status": "uploaded",
                "version": "1.0.0",
                "drift_monitoring": True,
                "auto_retrain": True
            }
            
            # Save to registry
            registry_file = self.registry_dir / f"{model_id}.json"
            with open(registry_file, 'w') as f:
                json.dump(model_info, f, indent=2)
            
            # Log to Supabase
            await supabase_client.client.table("user_models").insert({
                "model_id": model_id,
                "model_name": model_name,
                "file_path": str(model_path),
                "file_size": len(model_file),
                "format": file_ext,
                "description": description,
                "user_id": user_id,
                "status": "uploaded",
                "version": "1.0.0",
                "drift_monitoring": True,
                "auto_retrain": True,
                "created_at": datetime.utcnow().isoformat()
            }).execute()
            
            return {
                "success": True,
                "model_id": model_id,
                "message": f"Model '{model_name}' uploaded successfully",
                "model_info": model_info
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Model upload failed"
            }
    
    async def train_model(
        self,
        model_name: str,
        training_data: bytes,
        training_config: Dict[str, Any],
        user_id: str = "default"
    ) -> Dict[str, Any]:
        """Train a new model with provided data"""
        try:
            # Generate training job ID
            job_id = f"train_{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Save training data
            data_path = self.training_dir / f"{job_id}_data.csv"
            with open(data_path, 'wb') as f:
                f.write(training_data)
            
            # Create training job record
            training_job = {
                "job_id": job_id,
                "model_name": model_name,
                "user_id": user_id,
                "status": "training",
                "training_data_path": str(data_path),
                "config": training_config,
                "started_at": datetime.utcnow().isoformat(),
                "progress": 0
            }
            
            # Log to Supabase
            await supabase_client.client.table("training_jobs").insert({
                "job_id": job_id,
                "model_name": model_name,
                "user_id": user_id,
                "status": "training",
                "training_data_path": str(data_path),
                "config": json.dumps(training_config),
                "started_at": datetime.utcnow().isoformat(),
                "progress": 0
            }).execute()
            
            # Start training in background
            asyncio.create_task(self._train_model_async(training_job))
            
            return {
                "success": True,
                "job_id": job_id,
                "message": f"Training started for model '{model_name}'",
                "status": "training"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Training failed to start"
            }
    
    async def _train_model_async(self, training_job: Dict[str, Any]):
        """Background model training task"""
        try:
            # Simulate training process (replace with actual training logic)
            for progress in range(0, 101, 10):
                await asyncio.sleep(1)  # Simulate training time
                
                # Update progress in Supabase
                await supabase_client.client.table("training_jobs").update({
                    "progress": progress,
                    "status": "training" if progress < 100 else "completed"
                }).eq("job_id", training_job["job_id"]).execute()
            
            # Create model file (placeholder)
            model_id = f"{training_job['model_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            model_path = self.models_dir / f"{model_id}.pkl"
            
            # Save dummy model (replace with actual trained model)
            dummy_model = {"trained": True, "model_name": training_job["model_name"]}
            joblib.dump(dummy_model, model_path)
            
            # Register model
            model_info = {
                "model_id": model_id,
                "model_name": training_job["model_name"],
                "file_path": str(model_path),
                "format": ".pkl",
                "user_id": training_job["user_id"],
                "status": "trained",
                "version": "1.0.0",
                "drift_monitoring": True,
                "auto_retrain": True,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Save to registry
            registry_file = self.registry_dir / f"{model_id}.json"
            with open(registry_file, 'w') as f:
                json.dump(model_info, f, indent=2)
            
            # Log to Supabase
            await supabase_client.client.table("user_models").insert({
                "model_id": model_id,
                "model_name": training_job["model_name"],
                "file_path": str(model_path),
                "format": ".pkl",
                "user_id": training_job["user_id"],
                "status": "trained",
                "version": "1.0.0",
                "drift_monitoring": True,
                "auto_retrain": True,
                "created_at": datetime.utcnow().isoformat()
            }).execute()
            
            # Update training job
            await supabase_client.client.table("training_jobs").update({
                "status": "completed",
                "progress": 100,
                "completed_at": datetime.utcnow().isoformat(),
                "model_id": model_id
            }).eq("job_id", training_job["job_id"]).execute()
            
        except Exception as e:
            # Update training job with error
            await supabase_client.client.table("training_jobs").update({
                "status": "failed",
                "error": str(e),
                "completed_at": datetime.utcnow().isoformat()
            }).eq("job_id", training_job["job_id"]).execute()
    
    async def check_drift_and_retrain(self, model_id: str) -> Dict[str, Any]:
        """Check drift for a model and trigger retraining if needed"""
        try:
            # Get model info
            registry_file = self.registry_dir / f"{model_id}.json"
            if not registry_file.exists():
                return {"success": False, "error": "Model not found"}
            
            with open(registry_file, 'r') as f:
                model_info = json.load(f)
            
            if not model_info.get("drift_monitoring", False):
                return {"success": False, "error": "Drift monitoring disabled for this model"}
            
            # Check drift (simplified - in production, use actual drift detection)
            drift_score = await self._check_model_drift(model_id)
            
            if drift_score > self.drift_threshold and model_info.get("auto_retrain", False):
                # Trigger retraining
                retrain_job = await self._trigger_retraining(model_id, model_info)
                
                return {
                    "success": True,
                    "drift_detected": True,
                    "drift_score": drift_score,
                    "threshold": self.drift_threshold,
                    "retraining_triggered": True,
                    "retrain_job_id": retrain_job["job_id"],
                    "message": f"Drift detected ({drift_score:.2%}), retraining triggered"
                }
            else:
                return {
                    "success": True,
                    "drift_detected": False,
                    "drift_score": drift_score,
                    "threshold": self.drift_threshold,
                    "message": f"No significant drift detected ({drift_score:.2%})"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Drift check failed"
            }
    
    async def _check_model_drift(self, model_id: str) -> float:
        """Check drift for a specific model (simplified implementation)"""
        # In production, this would:
        # 1. Load the model
        # 2. Get recent production data
        # 3. Compare with training data
        # 4. Calculate drift score
        
        # For demo, return random drift score
        import random
        return random.uniform(0.1, 0.5)
    
    async def _trigger_retraining(self, model_id: str, model_info: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger retraining for a model"""
        # Create retraining job
        job_id = f"retrain_{model_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        retrain_job = {
            "job_id": job_id,
            "model_id": model_id,
            "model_name": model_info["model_name"],
            "user_id": model_info["user_id"],
            "status": "retraining",
            "triggered_by": "drift_detection",
            "started_at": datetime.utcnow().isoformat(),
            "progress": 0
        }
        
        # Log to Supabase
        await supabase_client.client.table("training_jobs").insert({
            "job_id": job_id,
            "model_id": model_id,
            "model_name": model_info["model_name"],
            "user_id": model_info["user_id"],
            "status": "retraining",
            "triggered_by": "drift_detection",
            "started_at": datetime.utcnow().isoformat(),
            "progress": 0
        }).execute()
        
        # Start retraining in background
        asyncio.create_task(self._retrain_model_async(retrain_job, model_info))
        
        return retrain_job
    
    async def _retrain_model_async(self, retrain_job: Dict[str, Any], model_info: Dict[str, Any]):
        """Background retraining task"""
        try:
            # Simulate retraining process
            for progress in range(0, 101, 20):
                await asyncio.sleep(1)
                
                await supabase_client.client.table("training_jobs").update({
                    "progress": progress,
                    "status": "retraining" if progress < 100 else "completed"
                }).eq("job_id", retrain_job["job_id"]).execute()
            
            # Create new model version
            new_model_id = f"{model_info['model_name']}_v2_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            new_model_path = self.models_dir / f"{new_model_id}.pkl"
            
            # Save retrained model (placeholder)
            retrained_model = {
                "trained": True, 
                "model_name": model_info["model_name"],
                "version": "2.0.0",
                "retrained_from": retrain_job["model_id"]
            }
            joblib.dump(retrained_model, new_model_path)
            
            # Update model registry
            new_model_info = model_info.copy()
            new_model_info.update({
                "model_id": new_model_id,
                "file_path": str(new_model_path),
                "version": "2.0.0",
                "retrained_from": retrain_job["model_id"],
                "created_at": datetime.utcnow().isoformat()
            })
            
            registry_file = self.registry_dir / f"{new_model_id}.json"
            with open(registry_file, 'w') as f:
                json.dump(new_model_info, f, indent=2)
            
            # Log to Supabase
            await supabase_client.client.table("user_models").insert({
                "model_id": new_model_id,
                "model_name": model_info["model_name"],
                "file_path": str(new_model_path),
                "format": ".pkl",
                "user_id": model_info["user_id"],
                "status": "retrained",
                "version": "2.0.0",
                "retrained_from": retrain_job["model_id"],
                "drift_monitoring": True,
                "auto_retrain": True,
                "created_at": datetime.utcnow().isoformat()
            }).execute()
            
            # Update retraining job
            await supabase_client.client.table("training_jobs").update({
                "status": "completed",
                "progress": 100,
                "completed_at": datetime.utcnow().isoformat(),
                "new_model_id": new_model_id
            }).eq("job_id", retrain_job["job_id"]).execute()
            
        except Exception as e:
            await supabase_client.client.table("training_jobs").update({
                "status": "failed",
                "error": str(e),
                "completed_at": datetime.utcnow().isoformat()
            }).eq("job_id", retrain_job["job_id"]).execute()
    
    async def get_models(self, user_id: str = "default") -> List[Dict[str, Any]]:
        """Get all models for a user"""
        try:
            # Get from Supabase
            result = await supabase_client.client.table("user_models").select("*").eq("user_id", user_id).execute()
            
            return result.data if result.data else []
            
        except Exception as e:
            return []
    
    async def get_training_jobs(self, user_id: str = "default") -> List[Dict[str, Any]]:
        """Get training jobs for a user"""
        try:
            result = await supabase_client.client.table("training_jobs").select("*").eq("user_id", user_id).execute()
            
            return result.data if result.data else []
            
        except Exception as e:
            return []


# Global instance
model_manager = ModelManager()

