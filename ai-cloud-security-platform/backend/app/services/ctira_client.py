"""
CTIRA Integration Client
Handles communication with CTIRA for threat analysis and drift monitoring
"""
import httpx
from typing import Dict, Any, Optional, List
from datetime import datetime

from app.core.config import settings
from app.core.supabase_client import supabase_client


class CTIRAClient:
    """Client for CTIRA API integration"""
    
    def __init__(self):
        self.base_url = settings.CTIRA_API_URL
        self.api_key = settings.CTIRA_API_KEY
        self.headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }
        self.client = httpx.AsyncClient(headers=self.headers, timeout=30.0)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check CTIRA health status"""
        try:
            response = await self.client.get(f"{self.base_url}/health")
            if response.status_code == 200:
                return {
                    "status": "healthy",
                    "ctira_response": response.json(),
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "status": "unhealthy",
                    "error": f"Status code: {response.status_code}",
                    "timestamp": datetime.utcnow().isoformat()
                }
        except Exception as e:
            return {
                "status": "unreachable",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def analyze_threat(self, threat_description: str) -> Dict[str, Any]:
        """
        Send threat to CTIRA for analysis
        
        Args:
            threat_description: The threat text to analyze
            
        Returns:
            Analysis results from CTIRA
        """
        try:
            payload = {"threat_description": threat_description}
            response = await self.client.post(
                f"{self.base_url}/api/v1/analyze",
                json=payload
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Log to Supabase
            await self._log_analysis(threat_description, result)
            
            return {
                "success": True,
                "analysis": result,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except httpx.HTTPError as e:
            error_msg = f"CTIRA API error: {str(e)}"
            print(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def batch_analyze(self, threats: List[str]) -> Dict[str, Any]:
        """
        Analyze multiple threats
        
        Args:
            threats: List of threat descriptions
            
        Returns:
            Batch analysis results
        """
        try:
            payload = {"threats": threats}
            response = await self.client.post(
                f"{self.base_url}/api/v1/analyze/batch",
                json=payload
            )
            response.raise_for_status()
            
            return {
                "success": True,
                "results": response.json(),
                "count": len(threats),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except httpx.HTTPError as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def get_model_metrics(self) -> Dict[str, Any]:
        """
        Get CTIRA model performance metrics for drift detection
        
        Returns:
            Model metrics including accuracy, latency, prediction counts
        """
        try:
            # Get health info
            health = await self.health_check()
            
            if health["status"] != "healthy":
                return {"error": "CTIRA is not healthy", "metrics": None}
            
            # Mock metrics for now - in production, CTIRA would expose a metrics endpoint
            metrics = {
                "model_name": "CTIRA-Llama-3.2-3B",
                "model_version": "1.0.0",
                "mode": health.get("ctira_response", {}).get("model_loaded", False),
                "total_predictions": 0,  # Would come from CTIRA stats
                "avg_response_time_ms": 0,
                "last_updated": datetime.utcnow().isoformat()
            }
            
            # Log metrics to Supabase for drift tracking
            await self._log_metrics(metrics)
            
            return {"success": True, "metrics": metrics}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_prediction_history(
        self, 
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get recent CTIRA predictions for drift analysis
        
        Args:
            limit: Number of recent predictions to fetch
            
        Returns:
            List of prediction records
        """
        try:
            # Fetch from Supabase where we log all CTIRA analyses
            predictions = await supabase_client.select(
                "ctira_analyses",
                limit=limit,
                order_by="created_at.desc"
            )
            return predictions
        except Exception as e:
            print(f"Error fetching prediction history: {str(e)}")
            return []
    
    async def calculate_drift_metrics(self) -> Dict[str, Any]:
        """
        Calculate drift metrics for CTIRA model
        
        Returns:
            Drift scores and analysis
        """
        try:
            # Get recent predictions
            recent = await self.get_prediction_history(limit=100)
            
            if len(recent) < 10:
                return {
                    "drift_detected": False,
                    "reason": "Insufficient data for drift detection",
                    "sample_count": len(recent)
                }
            
            # Simple drift detection based on prediction patterns
            # In production, this would use Evidently AI
            
            severities = [p.get("severity", "UNKNOWN") for p in recent]
            confidence_scores = [
                p.get("confidence", 0) 
                for p in recent 
                if "confidence" in p
            ]
            
            # Calculate basic statistics
            avg_confidence = (
                sum(confidence_scores) / len(confidence_scores) 
                if confidence_scores else 0
            )
            
            severity_dist = {}
            for sev in severities:
                severity_dist[sev] = severity_dist.get(sev, 0) + 1
            
            # Drift detection logic
            drift_detected = avg_confidence < 0.7  # Low confidence threshold
            
            drift_metrics = {
                "drift_detected": drift_detected,
                "drift_score": round(1 - avg_confidence, 3),
                "average_confidence": round(avg_confidence, 3),
                "severity_distribution": severity_dist,
                "sample_count": len(recent),
                "threshold": 0.3,
                "recommendation": (
                    "Consider retraining CTIRA model" 
                    if drift_detected 
                    else "Model performing normally"
                ),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Log drift metrics
            await supabase_client.insert("drift_logs", {
                "model_name": "CTIRA-Llama-3.2-3B",
                "drift_score": drift_metrics["drift_score"],
                "drift_detected": drift_detected,
                "metrics": drift_metrics,
                "created_at": datetime.utcnow().isoformat()
            })
            
            return drift_metrics
            
        except Exception as e:
            return {
                "error": str(e),
                "drift_detected": False
            }
    
    async def _log_analysis(
        self, 
        threat: str, 
        analysis: Dict[str, Any]
    ):
        """Log CTIRA analysis to Supabase"""
        try:
            await supabase_client.insert("ctira_analyses", {
                "threat_description": threat,
                "analysis_result": analysis,
                "severity": analysis.get("severity", "UNKNOWN"),
                "confidence": analysis.get("confidence", 0),
                "iocs_found": len(analysis.get("iocs", [])),
                "created_at": datetime.utcnow().isoformat()
            })
        except Exception as e:
            print(f"Error logging CTIRA analysis: {str(e)}")
    
    async def _log_metrics(self, metrics: Dict[str, Any]):
        """Log CTIRA metrics to Supabase"""
        try:
            await supabase_client.insert("ctira_metrics", {
                "metrics": metrics,
                "created_at": datetime.utcnow().isoformat()
            })
        except Exception as e:
            print(f"Error logging CTIRA metrics: {str(e)}")
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


# Global instance
ctira_client = CTIRAClient()
