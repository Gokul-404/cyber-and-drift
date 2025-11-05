"""
Threat Detection API Endpoints
Real-time security threat monitoring and analysis
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.services.threat_detector import threat_detector
from app.services.website_scanner import website_scanner
from app.services.cloud_scanner import cloud_scanner


router = APIRouter()


# Request/Response Models
class ThreatEvent(BaseModel):
    id: Optional[str] = None
    description: str
    source: Optional[str] = "unknown"
    features: Optional[List[float]] = None
    system_id: Optional[str] = None
    user_id: Optional[str] = None
    source_ip: Optional[str] = None


class ThreatAnalysisRequest(BaseModel):
    event: ThreatEvent
    use_ctira: bool = True


@router.get("/")
async def get_active_threats(
    severity: Optional[str] = None,
    limit: int = 50
):
    """
    Get active threats from the system
    
    - **severity**: Filter by severity (CRITICAL, HIGH, MEDIUM, LOW)
    - **limit**: Max number of threats to return (max 100)
    """
    if limit > 100:
        limit = 100
    
    threats = await threat_detector.get_active_threats(severity=severity, limit=limit)
    
    return {
        "threats": threats,
        "count": len(threats),
        "severity_filter": severity,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/analyze")
async def analyze_threat(request: ThreatAnalysisRequest):
    """
    Analyze a security event for threats
    
    - **event**: Event data including description, source, features
    - **use_ctira**: Whether to use CTIRA for deep analysis (default: true)
    
    Returns threat analysis with severity, confidence, and recommendations
    """
    try:
        event_data = request.event.dict()
        
        analysis = await threat_detector.analyze_event(
            event_data=event_data,
            use_ctira=request.use_ctira
        )
        
        return {
            "success": True,
            "analysis": analysis,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Threat analysis failed: {str(e)}"
        )


@router.get("/statistics")
async def get_threat_statistics():
    """
    Get threat statistics and metrics
    
    Returns aggregated statistics including:
    - Total threats
    - By severity
    - By pattern type
    """
    stats = await threat_detector.get_threat_statistics()
    
    return {
        "statistics": stats,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/{threat_id}")
async def get_threat_details(threat_id: str):
    """
    Get detailed information about a specific threat
    
    - **threat_id**: The threat identifier
    """
    # This would fetch from database
    # For now, return placeholder
    return {
        "threat_id": threat_id,
        "message": "Threat detail retrieval not yet implemented",
        "note": "Will fetch from Supabase threat_logs table"
    }


@router.post("/batch-analyze")
async def batch_analyze_threats(
    events: List[ThreatEvent],
    use_ctira: bool = True,
    background_tasks: BackgroundTasks = None
):
    """
    Analyze multiple security events in batch
    
    - **events**: List of threat events (max 50)
    - **use_ctira**: Use CTIRA for analysis
    
    Processes events and returns aggregated results
    """
    if len(events) > 50:
        raise HTTPException(
            status_code=400,
            detail="Maximum 50 events per batch"
        )
    
    results = []
    
    for event in events:
        try:
            analysis = await threat_detector.analyze_event(
                event_data=event.dict(),
                use_ctira=use_ctira
            )
            results.append({
                "event_id": event.id,
                "success": True,
                "analysis": analysis
            })
        except Exception as e:
            results.append({
                "event_id": event.id,
                "success": False,
                "error": str(e)
            })
    
    # Calculate summary
    critical_count = sum(1 for r in results if r.get("analysis", {}).get("severity") == "CRITICAL")
    high_count = sum(1 for r in results if r.get("analysis", {}).get("severity") == "HIGH")
    
    return {
        "total_events": len(events),
        "results": results,
        "summary": {
            "critical": critical_count,
            "high": high_count,
            "analyzed": sum(1 for r in results if r["success"]),
            "failed": sum(1 for r in results if not r["success"])
        },
        "timestamp": datetime.utcnow().isoformat()
    }


# Website Threat Scanning
class WebsiteScanRequest(BaseModel):
    url: str
    use_apis: bool = False  # Set to True to use external APIs (requires API keys)


@router.post("/scan-website")
async def scan_website(request: WebsiteScanRequest):
    """
    Scan a website URL for security threats
    
    - **url**: The website URL to scan (e.g., https://example.com)
    - **use_apis**: Use external threat intelligence APIs (Google Safe Browsing, VirusTotal)
    
    Returns:
    - Threat analysis with severity, detected threats, and recommendations
    - Threat categories for visualization
    - Security indicators (SSL, redirects, etc.)
    """
    try:
        # Validate URL format
        if not request.url.startswith(('http://', 'https://')):
            raise HTTPException(
                status_code=400,
                detail="Invalid URL format. Must start with http:// or https://"
            )
        
        # Perform comprehensive scan
        scan_results = await website_scanner.scan_url(
            url=request.url,
            use_apis=request.use_apis
        )
        
        return {
            "success": True,
            "scan_results": scan_results,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Website scan failed: {str(e)}"
        )


@router.get("/scan-history")
async def get_scan_history(limit: int = 20):
    """
    Get recent website scan history
    
    - **limit**: Number of recent scans to return (max 100)
    """
    if limit > 100:
        limit = 100
    
    # This would fetch from Supabase
    # For now, return placeholder
    return {
        "scans": [],
        "count": 0,
        "message": "Scan history will be fetched from database",
        "timestamp": datetime.utcnow().isoformat()
    }


# Cloud Platform Scanning
class CloudScanRequest(BaseModel):
    platform: str  # aws, azure, or gcp
    simulate: bool = True  # Use simulated data for demo


@router.post("/scan-cloud")
async def scan_cloud_platform(request: CloudScanRequest):
    """
    Scan cloud platform for security misconfigurations
    
    - **platform**: Cloud platform (aws, azure, gcp)
    - **simulate**: Use simulated data for demo (default: True)
    
    Returns:
    - Security findings with severity levels
    - Compliance score
    - Resource breakdown
    - Remediation recommendations
    """
    try:
        # Validate platform
        platform = request.platform.lower()
        if platform not in ['aws', 'azure', 'gcp']:
            raise HTTPException(
                status_code=400,
                detail="Invalid platform. Must be: aws, azure, or gcp"
            )
        
        # Perform cloud security scan
        scan_results = await cloud_scanner.scan_cloud_platform(
            platform=platform,
            simulate=request.simulate
        )
        
        return {
            "success": True,
            "scan_results": scan_results,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Cloud platform scan failed: {str(e)}"
        )
