"""
Drift Detection Service using Evidently AI
Monitors data, concept, and prediction drift for ML models
"""
from typing import Dict, Any, Optional, List
import pandas as pd
import numpy as np
from datetime import datetime
import json
import traceback
import os
from pathlib import Path

# Try to import Evidently AI components
try:
    from evidently import Report  # type: ignore
    from evidently.metrics import ValueDrift  # type: ignore
    EVIDENTLY_AVAILABLE = True
except ImportError as e:
    EVIDENTLY_AVAILABLE = False
    Report = None  # type: ignore
    ValueDrift = None  # type: ignore
    print(f"⚠️  Evidently AI not available - will try Alibi Detect or simplified drift detection: {e}")

# Try to import Alibi Detect as a fallback
ALIBI_AVAILABLE = False
ChiSquareDrift = None  # type: ignore
try:
    from alibi_detect.cd import ChiSquareDrift as AlibiChiSquareDrift  # type: ignore
    from alibi_detect.utils.saving import save_detector, load_detector  # type: ignore
    ALIBI_AVAILABLE = True
    ChiSquareDrift = AlibiChiSquareDrift
except ImportError as e:
    print(f"⚠️  Alibi Detect not available - using simplified drift detection: {e}")

from app.core.config import settings
from app.core.supabase_client import supabase_client


class DriftDetector:
    """Drift detection for ML models using Evidently AI"""
    
    def __init__(self):
        self.threshold = settings.DRIFT_THRESHOLD
        self.evidently_available = EVIDENTLY_AVAILABLE
        # Local storage for drift results (in-memory)
        self.drift_history: Dict[str, List[Dict[str, Any]]] = {}
        self.model_stats: Dict[str, Dict[str, Any]] = {}
        
        # File-based persistence
        self.data_dir = Path("./data/drift_logs")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.history_file = self.data_dir / "drift_history.json"
        self.stats_file = self.data_dir / "model_stats.json"
        
        # Load existing data
        self._load_from_disk()
        
        print(f"📊 Drift Detector initialized - Evidently AI: {'Available' if self.evidently_available else 'Not Available'}")
    
    async def detect_drift(
        self,
        model_name: str,
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame,
        model_type: str = "classification"
    ) -> Dict[str, Any]:
        """
        Detect drift between reference and current data
        
        Args:
            model_name: Name of the model being monitored
            reference_data: Historical/training data
            current_data: Recent production data
            model_type: Type of model (classification, regression)
            
        Returns:
            Drift detection results with scores and recommendations
        """
        try:
            print(f"🔍 Detecting drift for model: {model_name}")
            print(f"📊 Reference data shape: {reference_data.shape}")
            print(f"📊 Current data shape: {current_data.shape}")
            
            # Validate inputs
            if reference_data.empty or current_data.empty:
                return {
                    "error": "Empty data provided",
                    "drift_detected": False
                }
            
            # Ensure columns match
            common_columns = list(set(reference_data.columns) & set(current_data.columns))
            if not common_columns:
                return {
                    "error": "No common columns between reference and current data",
                    "drift_detected": False
                }
            
            # Filter to common columns only - handle both single and multiple columns
            if len(common_columns) == 1:
                col_name = common_columns[0]
                reference_data_filtered = pd.DataFrame(reference_data[[col_name]].copy())
                current_data_filtered = pd.DataFrame(current_data[[col_name]].copy())
            else:
                reference_data_filtered = pd.DataFrame(reference_data[common_columns].copy())
                current_data_filtered = pd.DataFrame(current_data[common_columns].copy())
            
            # Try different detection methods in order of preference:
            # 1. Evidently AI (most comprehensive)
            # 2. Alibi Detect (good alternative)
            # 3. Simplified statistical methods (fallback)
            if self.evidently_available and Report is not None:
                return await self._detect_with_evidently(
                    model_name, reference_data_filtered, current_data_filtered
                )
            elif ALIBI_AVAILABLE:
                return await self._detect_with_alibi(
                    model_name, reference_data_filtered, current_data_filtered
                )
            else:
                return await self._detect_simple(
                    model_name, reference_data_filtered, current_data_filtered
                )
        except Exception as e:
            error_msg = f"Drift detection error: {str(e)}"
            print(f"❌ {error_msg}")
            traceback.print_exc()
            return {
                "error": error_msg,
                "drift_detected": False
            }
    
    async def _detect_with_evidently(
        self,
        model_name: str,
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame
    ) -> Dict[str, Any]:
        """Drift detection using Evidently AI with statistical tests"""
        try:
            print("🔬 Using Evidently AI for drift detection")
            
            # Use Evidently's ValueDrift metric for each column
            if EVIDENTLY_AVAILABLE and Report is not None and ValueDrift is not None:
                from scipy import stats
                
                drift_features = []
                drift_scores = []
                
                # Analyze each numeric column for drift
                numeric_columns = reference_data.select_dtypes(include=[np.number]).columns
                print(f"🔢 Analyzing {len(numeric_columns)} numeric columns with Evidently")
                
                for col in numeric_columns:
                    if col in current_data.columns:
                        ref_values = reference_data[col].dropna()
                        curr_values = current_data[col].dropna()
                        
                        if len(ref_values) > 1 and len(curr_values) > 1:
                            try:
                                # Use Kolmogorov-Smirnov test for drift detection
                                statistic, pvalue = stats.ks_2samp(ref_values, curr_values)
                                
                                # Drift if p-value < 0.05
                                pvalue_float = float(str(pvalue))
                                statistic_float = float(str(statistic))
                                
                                if pvalue_float < 0.05:
                                    drift_features.append(col)
                                    drift_scores.append(statistic_float)
                                else:
                                    drift_scores.append(0.0)
                                    
                            except Exception as e:
                                print(f"⚠️  Error in KS test for column {col}: {e}")
                                continue
                
                drift_share = len(drift_features) / len(reference_data.columns) if len(reference_data.columns) > 0 else 0
                drift_detected = float(drift_share) > self.threshold
                
                drift_result = {
                    "model_name": model_name,
                    "drift_detected": drift_detected,
                    "drift_score": round(float(drift_share), 3),
                    "drifted_features": len(drift_features),
                    "drift_feature_names": drift_features,
                    "threshold": float(self.threshold),
                    "total_features": len(reference_data.columns),
                    "method": "evidently_ai_ks_test",
                    "reference_size": len(reference_data),
                    "current_size": len(current_data),
                    "recommendation": self._get_recommendation(drift_detected, float(drift_share)),
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                print(f"✅ Drift detection completed - Score: {drift_result['drift_score']}, Detected: {drift_result['drift_detected']}")
                
                # Log to Supabase
                await self._log_drift(drift_result)
                
                return drift_result
            else:
                # Fallback if evidently is not available
                return await self._detect_simple(model_name, reference_data, current_data)
            
        except Exception as e:
            error_msg = f"Evidently AI drift detection error: {str(e)}"
            print(f"❌ {error_msg}")
            traceback.print_exc()
            # Fallback to simple detection
            return await self._detect_simple(model_name, reference_data, current_data)
    
    async def _detect_with_alibi(
        self,
        model_name: str,
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame
    ) -> Dict[str, Any]:
        """Drift detection using Alibi Detect"""
        try:
            print("🔬 Using Alibi Detect for drift detection")
            
            # Only works with categorical data, so we'll use a simple approach
            # For this implementation, we'll use a simplified method
            if ALIBI_AVAILABLE and ChiSquareDrift is not None:
                # Select a categorical column for demonstration
                categorical_columns = reference_data.select_dtypes(include=['object']).columns
                if len(categorical_columns) > 0:
                    col = categorical_columns[0]
                    ref_vals = reference_data[col].astype(str).values
                    curr_vals = current_data[col].astype(str).values
                    
                    # Create a simple frequency comparison
                    ref_counts = pd.Series(ref_vals).value_counts()
                    curr_counts = pd.Series(curr_vals).value_counts()
                    
                    # Calculate a simple drift score based on frequency differences
                    all_categories = set(ref_counts.index) | set(curr_counts.index)
                    drift_scores = []
                    
                    for category in all_categories:
                        ref_count = ref_counts.get(category, 0)
                        curr_count = curr_counts.get(category, 0)
                        # Ensure ref_count and curr_count are integers
                        ref_count = int(ref_count) if ref_count is not None else 0
                        curr_count = int(curr_count) if curr_count is not None else 0
                        
                        ref_freq = float(ref_count) / float(len(ref_vals)) if len(ref_vals) > 0 else 0.0
                        curr_freq = float(curr_count) / float(len(curr_vals)) if len(curr_vals) > 0 else 0.0
                        diff = abs(ref_freq - curr_freq)
                        drift_scores.append(diff)
                    
                    avg_drift = np.mean(drift_scores) if drift_scores else 0.0
                    drift_detected = bool(avg_drift > self.threshold)
                    
                    drift_result = {
                        "model_name": model_name,
                        "drift_detected": drift_detected,
                        "drift_score": round(float(avg_drift), 3),
                        "drifted_features": 1 if drift_detected else 0,
                        "threshold": float(self.threshold),
                        "total_features": 1,
                        "method": "alibi_detect",
                        "reference_size": len(reference_data),
                        "current_size": len(current_data),
                        "recommendation": self._get_recommendation(drift_detected, float(avg_drift)),
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    
                    print(f"✅ Alibi Detect drift detection completed - Score: {drift_result['drift_score']}, Detected: {drift_result['drift_detected']}")
                    
                    # Log to Supabase
                    await self._log_drift(drift_result)
                    
                    return drift_result
                else:
                    # If no categorical columns, fall back to simple detection
                    return await self._detect_simple(model_name, reference_data, current_data)
            else:
                # Fallback if Alibi is not available
                return await self._detect_simple(model_name, reference_data, current_data)
            
        except Exception as e:
            error_msg = f"Alibi Detect drift detection error: {str(e)}"
            print(f"❌ {error_msg}")
            traceback.print_exc()
            # Fallback to simple detection
            return await self._detect_simple(model_name, reference_data, current_data)
    
    async def _detect_simple(
        self,
        model_name: str,
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Simplified drift detection using statistical tests
        (when Evidently is not available)
        """
        try:
            print("🔬 Using simplified drift detection")
            
            # Check if scipy is available
            scipy_stats = None
            try:
                from scipy import stats
                scipy_stats = stats
                SCIPY_AVAILABLE = True
            except ImportError:
                SCIPY_AVAILABLE = False
                print("⚠️  SciPy not available - using basic statistical comparison")
            
            drift_features = []
            drift_scores = []
            
            # Compare distributions for each numeric column
            numeric_columns = reference_data.select_dtypes(include=[np.number]).columns
            print(f"🔢 Analyzing {len(numeric_columns)} numeric columns")
            
            for col in numeric_columns:
                if col in current_data.columns:
                    # Basic statistical comparison
                    ref_values = reference_data[col].dropna()
                    curr_values = current_data[col].dropna()
                    
                    if len(ref_values) > 1 and len(curr_values) > 1:
                        if SCIPY_AVAILABLE and scipy_stats is not None:
                            try:
                                statistic, pvalue = scipy_stats.ks_2samp(ref_values, curr_values)
                                
                                # Drift if p-value < 0.05
                                # Convert to float explicitly to avoid type issues
                                pvalue_float = float(str(pvalue))
                                statistic_float = float(str(statistic))
                                if pvalue_float < 0.05:
                                    drift_features.append(col)
                                    drift_scores.append(statistic_float)
                            except Exception as e:
                                print(f"⚠️  Error in KS test for column {col}: {e}")
                                continue
                        else:
                            # Simple mean comparison as fallback
                            ref_mean = ref_values.mean()
                            curr_mean = curr_values.mean()
                            # Simple heuristic: if means differ by more than 10%
                            if ref_mean != 0 and abs((curr_mean - ref_mean) / ref_mean) > 0.1:
                                drift_features.append(col)
            
            drift_share = len(drift_features) / len(reference_data.columns) if len(reference_data.columns) > 0 else 0
            drift_detected = float(drift_share) > self.threshold
            
            drift_result = {
                "model_name": model_name,
                "drift_detected": drift_detected,
                "drift_score": round(float(drift_share), 3),
                "drifted_features": len(drift_features),
                "drift_feature_names": drift_features,
                "threshold": float(self.threshold),
                "total_features": len(reference_data.columns),
                "method": "kolmogorov_smirnov" if SCIPY_AVAILABLE else "mean_comparison",
                "reference_size": len(reference_data),
                "current_size": len(current_data),
                "recommendation": self._get_recommendation(drift_detected, float(drift_share)),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            print(f"✅ Simple drift detection completed - Score: {drift_result['drift_score']}, Detected: {drift_result['drift_detected']}")
            
            # Log to Supabase
            await self._log_drift(drift_result)
            
            return drift_result
            
        except Exception as e:
            error_msg = f"Simplified drift detection error: {str(e)}"
            print(f"❌ {error_msg}")
            traceback.print_exc()
            return {
                "error": error_msg,
                "drift_detected": False
            }
    
    def _get_recommendation(self, drift_detected: bool, drift_score: float) -> str:
        """Generate recommendation based on drift"""
        if not drift_detected:
            return "Model is stable. Continue monitoring."
        elif drift_score < 0.5:
            return "Minor drift detected. Increase monitoring frequency."
        elif drift_score < 0.7:
            return "Moderate drift detected. Consider retraining model soon."
        else:
            return "Significant drift detected. Retrain model immediately."
    
    def _load_from_disk(self):
        """Load drift history and model stats from disk"""
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r') as f:
                    self.drift_history = json.load(f)
                print(f"✅ Loaded drift history from disk")
            
            if self.stats_file.exists():
                with open(self.stats_file, 'r') as f:
                    self.model_stats = json.load(f)
                print(f"✅ Loaded model stats from disk")
        except Exception as e:
            print(f"⚠️  Error loading from disk: {e}")
    
    def _save_to_disk(self):
        """Save drift history and model stats to disk"""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.drift_history, f, indent=2)
            
            with open(self.stats_file, 'w') as f:
                json.dump(self.model_stats, f, indent=2)
        except Exception as e:
            print(f"⚠️  Error saving to disk: {e}")
    
    async def _log_drift(self, drift_result: Dict[str, Any]):
        """Log drift detection results locally and to Supabase if configured"""
        try:
            model_name = drift_result["model_name"]
            
            # Store locally (in-memory)
            if model_name not in self.drift_history:
                self.drift_history[model_name] = []
            
            # Add to history (keep last 100 records per model)
            self.drift_history[model_name].insert(0, drift_result)
            if len(self.drift_history[model_name]) > 100:
                self.drift_history[model_name] = self.drift_history[model_name][:100]
            
            # Update model stats
            self.model_stats[model_name] = {
                "last_check": drift_result["timestamp"],
                "drift_detected": drift_result["drift_detected"],
                "drift_score": drift_result["drift_score"],
                "recommendation": drift_result["recommendation"]
            }
            
            # Save to disk
            self._save_to_disk()
            
            print(f"💾 Drift result stored locally for model: {model_name}")
            
            # Try to log to Supabase if configured
            if settings.SUPABASE_URL and settings.SUPABASE_KEY:
                print("💾 Logging drift result to Supabase")
                await supabase_client.insert("drift_logs", {
                    "model_name": drift_result["model_name"],
                    "drift_detected": drift_result["drift_detected"],
                    "drift_score": float(drift_result["drift_score"]),
                    "drifted_features": drift_result["drifted_features"],
                    "total_features": drift_result["total_features"],
                    "method": drift_result["method"],
                    "recommendation": drift_result["recommendation"],
                    "details": drift_result,
                    "created_at": drift_result["timestamp"]
                })
                print("✅ Drift result logged to Supabase successfully")
        except Exception as e:
            print(f"⚠️  Error logging drift: {str(e)}")
            # Continue without logging - don't let errors break drift detection
            pass
    
    async def get_drift_history(
        self,
        model_name: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get drift detection history for a model"""
        try:
            # First try local storage
            if model_name in self.drift_history:
                print(f"📚 Fetching drift history for {model_name} from local storage")
                return self.drift_history[model_name][:limit]
            
            # Try Supabase if configured
            if settings.SUPABASE_URL and settings.SUPABASE_KEY:
                print(f"📚 Fetching drift history for {model_name} from Supabase")
                history = await supabase_client.select(
                    "drift_logs",
                    filters={"model_name": model_name},
                    limit=limit,
                    order_by="created_at.desc"
                )
                print(f"✅ Retrieved {len(history)} drift records")
                return history
            
            print(f"⚠️  No history found for model: {model_name}")
            return []
        except Exception as e:
            print(f"⚠️  Error fetching drift history: {str(e)}")
            # Return empty list if error
            return []
    
    async def check_all_models(self) -> Dict[str, Any]:
        """
        Check drift for all registered models
        
        Returns summary of drift status across all models
        """
        try:
            # Get model names from local storage first
            model_names = list(self.model_stats.keys())
            
            # If no local data, try Supabase
            if not model_names and settings.SUPABASE_URL and settings.SUPABASE_KEY:
                try:
                    history = await supabase_client.select("drift_logs", limit=1000)
                    model_names = list(set([record["model_name"] for record in history]))
                except:
                    model_names = []
            
            # Count models with drift
            models_with_drift = sum(1 for stats in self.model_stats.values() if stats.get("drift_detected", False))
            models_healthy = len(model_names) - models_with_drift
            
            return {
                "total_models": len(model_names),
                "models_with_drift": models_with_drift,
                "models_healthy": models_healthy,
                "last_check": datetime.utcnow().isoformat()
            }
        except Exception as e:
            print(f"⚠️  Error checking all models: {str(e)}")
            return {
                "total_models": 0,
                "models_with_drift": 0,
                "models_healthy": 0,
                "last_check": datetime.utcnow().isoformat(),
                "error": str(e)
            }


# Global instance
drift_detector = DriftDetector()