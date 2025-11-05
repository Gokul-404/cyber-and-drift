"""
Threat Detection Engine
AI-powered anomaly detection and behavioral analysis
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import numpy as np
from sklearn.ensemble import IsolationForest
import re

from app.core.config import settings
from app.core.supabase_client import supabase_client
from app.services.ctira_client import ctira_client


class ThreatDetector:
    """Threat detection using anomaly detection and pattern matching"""
    
    def __init__(self):
        self.anomaly_threshold = settings.ANOMALY_THRESHOLD
        self.severity_threshold = settings.THREAT_SEVERITY_THRESHOLD
        
        # Initialize anomaly detector
        self.anomaly_model = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        
        # Threat patterns (simple regex for demo)
        self.threat_patterns = {
            "sql_injection": r"(union|select|insert|delete|drop|update)\s+(from|into|table)",
            "xss": r"<script|javascript:|onerror=|onload=",
            "command_injection": r"(;|\||&&)\s*(rm|cat|ls|curl|wget)",
            "path_traversal": r"\.\./|\.\.\\",
            "ddos": r"(flood|amplification|syn.*flood)",
            "brute_force": r"(failed.*login|authentication.*failed).*\d{3,}",
        }
    
    async def analyze_event(
        self,
        event_data: Dict[str, Any],
        use_ctira: bool = True
    ) -> Dict[str, Any]:
        """
        Analyze a security event for threats
        
        Args:
            event_data: Event data to analyze
            use_ctira: Whether to use CTIRA for deep analysis
            
        Returns:
            Threat analysis results
        """
        try:
            # Extract event description
            description = event_data.get("description", "")
            source = event_data.get("source", "unknown")
            
            # Pattern matching
            pattern_results = self._check_patterns(description)
            
            # Anomaly detection (if we have features)
            anomaly_score = 0.0
            if "features" in event_data:
                anomaly_score = self._detect_anomaly(event_data["features"])
            
            # Calculate base severity
            severity, confidence = self._calculate_severity(
                pattern_results,
                anomaly_score
            )
            
            threat_analysis = {
                "event_id": event_data.get("id", "unknown"),
                "source": source,
                "description": description,
                "severity": severity,
                "confidence": round(confidence, 3),
                "anomaly_score": round(anomaly_score, 3),
                "patterns_detected": pattern_results,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Use CTIRA for deep analysis if enabled
            if use_ctira and settings.ENABLE_CTIRA_INTEGRATION and description:
                ctira_result = await ctira_client.analyze_threat(description)
                if ctira_result.get("success"):
                    threat_analysis["ctira_analysis"] = ctira_result.get("analysis")
                    # Override severity if CTIRA provides it
                    ctira_severity = ctira_result.get("analysis", {}).get("severity")
                    if ctira_severity:
                        threat_analysis["severity"] = ctira_severity
            
            # Log threat
            await self._log_threat(threat_analysis)
            
            return threat_analysis
            
        except Exception as e:
            print(f"Threat analysis error: {str(e)}")
            return {
                "error": str(e),
                "severity": "UNKNOWN"
            }
    
    def _check_patterns(self, text: str) -> List[str]:
        """Check for known threat patterns"""
        detected = []
        text_lower = text.lower()
        
        for threat_type, pattern in self.threat_patterns.items():
            if re.search(pattern, text_lower, re.IGNORECASE):
                detected.append(threat_type)
        
        return detected
    
    def _detect_anomaly(self, features: List[float]) -> float:
        """
        Detect anomalies in feature vector
        
        Returns anomaly score (higher = more anomalous)
        """
        try:
            # Reshape for sklearn
            X = np.array(features).reshape(1, -1)
            
            # Predict (-1 for anomaly, 1 for normal)
            prediction = self.anomaly_model.predict(X)[0]
            
            # Get anomaly score
            score = self.anomaly_model.score_samples(X)[0]
            
            # Normalize to 0-1 range (more negative = more anomalous)
            anomaly_score = 1.0 / (1.0 + np.exp(score))
            
            return float(anomaly_score)
        except:
            return 0.0
    
    def _calculate_severity(
        self,
        patterns: List[str],
        anomaly_score: float
    ) -> tuple[str, float]:
        """
        Calculate threat severity and confidence
        
        Returns (severity_level, confidence_score)
        """
        # Severity mapping
        high_severity_patterns = [
            "sql_injection", "command_injection", "xss"
        ]
        medium_severity_patterns = [
            "path_traversal", "brute_force"
        ]
        
        # Calculate base confidence
        confidence = 0.5
        
        if any(p in high_severity_patterns for p in patterns):
            severity = "CRITICAL"
            confidence = 0.9
        elif any(p in medium_severity_patterns for p in patterns):
            severity = "HIGH"
            confidence = 0.8
        elif len(patterns) > 0:
            severity = "MEDIUM"
            confidence = 0.7
        elif anomaly_score > self.anomaly_threshold:
            severity = "MEDIUM"
            confidence = anomaly_score
        else:
            severity = "LOW"
            confidence = 0.6
        
        return severity, confidence
    
    async def _log_threat(self, threat_data: Dict[str, Any]):
        """Log threat to Supabase"""
        try:
            await supabase_client.insert("threat_logs", {
                "event_id": threat_data.get("event_id"),
                "source": threat_data.get("source"),
                "description": threat_data.get("description"),
                "severity": threat_data.get("severity"),
                "confidence": threat_data.get("confidence"),
                "anomaly_score": threat_data.get("anomaly_score"),
                "patterns_detected": threat_data.get("patterns_detected", []),
                "analysis": threat_data,
                "created_at": threat_data.get("timestamp")
            })
        except Exception as e:
            print(f"Error logging threat: {str(e)}")
    
    async def get_active_threats(
        self,
        severity: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get active threats from the system"""
        try:
            filters = {}
            if severity:
                filters["severity"] = severity
            
            threats = await supabase_client.select(
                "threat_logs",
                filters=filters,
                limit=limit,
                order_by="created_at.desc"
            )
            return threats
        except Exception as e:
            print(f"Error fetching threats: {str(e)}")
            return []
    
    async def get_threat_statistics(self) -> Dict[str, Any]:
        """Get threat statistics"""
        try:
            all_threats = await supabase_client.select("threat_logs", limit=1000)
            
            # Calculate statistics
            total = len(all_threats)
            by_severity = {}
            by_pattern = {}
            
            for threat in all_threats:
                # Count by severity
                sev = threat.get("severity", "UNKNOWN")
                by_severity[sev] = by_severity.get(sev, 0) + 1
                
                # Count by pattern
                patterns = threat.get("patterns_detected", [])
                for pattern in patterns:
                    by_pattern[pattern] = by_pattern.get(pattern, 0) + 1
            
            return {
                "total_threats": total,
                "by_severity": by_severity,
                "by_pattern": by_pattern,
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            print(f"Error getting statistics: {str(e)}")
            return {"error": str(e)}


# Global instance
threat_detector = ThreatDetector()
