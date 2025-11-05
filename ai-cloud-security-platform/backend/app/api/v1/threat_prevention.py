"""
Threat Prevention API Endpoints
Automated defensive actions and response management
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.services.threat_prevention import threat_prevention


router = APIRouter()


# Request/Response Models
class PreventionRequest(BaseModel):
    threat_id: str
    threat_data: Dict[str, Any]
    manual_override: bool = False


class ConfigurePreventionRequest(BaseModel):
    auto_response_enabled: bool = True
    severity_threshold: str = "MEDIUM"  # Only respond to MEDIUM and above


@router.post("/respond")
async def respond_to_threat(request: PreventionRequest):
    """
    Execute automated response to a threat
    
    - **threat_id**: Identifier of the threat
    - **threat_data**: Threat analysis data
    - **manual_override**: If true, only recommend actions (don't execute)
    
    Returns executed actions and their results
    """
    try:
        response = await threat_prevention.respond_to_threat(
            threat_data=request.threat_data,
            manual_override=request.manual_override
        )
        
        return {
            "success": True,
            "response": response,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prevention response failed: {str(e)}"
        )


@router.get("/history")
async def get_response_history(limit: int = 50):
    """
    Get history of prevention actions taken
    
    - **limit**: Max number of records (max 100)
    
    Returns list of past prevention responses
    """
    if limit > 100:
        limit = 100
    
    history = await threat_prevention.get_response_history(limit=limit)
    
    return {
        "history": history,
        "count": len(history),
        "limit": limit,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/status")
async def get_prevention_status():
    """
    Get threat prevention system status
    
    Returns whether auto-prevention is enabled and configuration
    """
    return {
        "enabled": threat_prevention.enabled,
        "auto_actions_configured": bool(threat_prevention.auto_actions),
        "action_types_available": [
            "block_ip",
            "quarantine_user",
            "revoke_credentials",
            "close_port",
            "rate_limit",
            "alert_soc",
            "isolate_system",
            "kill_process"
        ],
        "severity_mappings": {
            "CRITICAL": len(threat_prevention.auto_actions.get("CRITICAL", [])),
            "HIGH": len(threat_prevention.auto_actions.get("HIGH", [])),
            "MEDIUM": len(threat_prevention.auto_actions.get("MEDIUM", [])),
            "LOW": len(threat_prevention.auto_actions.get("LOW", []))
        },
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/configure")
async def configure_prevention(request: ConfigurePreventionRequest):
    """
    Configure threat prevention settings
    
    - **auto_response_enabled**: Enable/disable automatic responses
    - **severity_threshold**: Minimum severity for auto-response
    
    Note: This is a simplified configuration endpoint
    """
    # In production, this would update database configuration
    return {
        "success": True,
        "configuration": {
            "auto_response_enabled": request.auto_response_enabled,
            "severity_threshold": request.severity_threshold
        },
        "message": "Configuration updated (in-memory only for demo)",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/actions")
async def get_available_actions():
    """
    Get list of available prevention actions
    
    Returns all action types and their descriptions
    """
    return {
        "actions": [
            {
                "type": "block_ip",
                "name": "Block IP Address",
                "description": "Add IP to firewall block list",
                "severity": ["CRITICAL", "HIGH", "MEDIUM"]
            },
            {
                "type": "quarantine_user",
                "name": "Quarantine User",
                "description": "Suspend user account",
                "severity": ["CRITICAL", "HIGH"]
            },
            {
                "type": "revoke_credentials",
                "name": "Revoke Credentials",
                "description": "Invalidate user tokens/sessions",
                "severity": ["CRITICAL", "HIGH"]
            },
            {
                "type": "close_port",
                "name": "Close Network Port",
                "description": "Block specific network port",
                "severity": ["CRITICAL", "HIGH"]
            },
            {
                "type": "rate_limit",
                "name": "Apply Rate Limiting",
                "description": "Throttle requests from source",
                "severity": ["HIGH", "MEDIUM"]
            },
            {
                "type": "alert_soc",
                "name": "Alert SOC Team",
                "description": "Send notification to security team",
                "severity": ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
            },
            {
                "type": "isolate_system",
                "name": "Isolate System",
                "description": "Network isolation of compromised system",
                "severity": ["CRITICAL"]
            },
            {
                "type": "kill_process",
                "name": "Terminate Process",
                "description": "Kill malicious process",
                "severity": ["CRITICAL", "HIGH"]
            }
        ],
        "total": 8
    }
