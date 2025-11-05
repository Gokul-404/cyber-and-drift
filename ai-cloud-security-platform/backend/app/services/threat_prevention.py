"""
Threat Prevention Engine
Automated defensive actions and Zero-Trust enforcement
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

from app.core.config import settings
from app.core.supabase_client import supabase_client


class ActionType(str, Enum):
    BLOCK_IP = "block_ip"
    QUARANTINE_USER = "quarantine_user"
    REVOKE_CREDENTIALS = "revoke_credentials"
    CLOSE_PORT = "close_port"
    RATE_LIMIT = "rate_limit"
    ALERT_SOC = "alert_soc"
    ISOLATE_SYSTEM = "isolate_system"
    KILL_PROCESS = "kill_process"


class ThreatPrevention:
    """
    Automated threat prevention and response
    
    Executes defensive actions based on threat severity
    """
    
    def __init__(self):
        self.enabled = settings.ENABLE_THREAT_PREVENTION
        self.auto_actions = {
            "CRITICAL": [
                ActionType.BLOCK_IP,
                ActionType.ISOLATE_SYSTEM,
                ActionType.ALERT_SOC
            ],
            "HIGH": [
                ActionType.BLOCK_IP,
                ActionType.RATE_LIMIT,
                ActionType.ALERT_SOC
            ],
            "MEDIUM": [
                ActionType.RATE_LIMIT,
                ActionType.ALERT_SOC
            ],
            "LOW": [
                ActionType.ALERT_SOC
            ]
        }
    
    async def respond_to_threat(
        self,
        threat_data: Dict[str, Any],
        manual_override: bool = False
    ) -> Dict[str, Any]:
        """
        Execute automated response to a threat
        
        Args:
            threat_data: Threat analysis data
            manual_override: If True, skip automatic execution (advisory mode)
            
        Returns:
            Response execution results
        """
        if not self.enabled and not manual_override:
            return {
                "status": "disabled",
                "message": "Threat prevention is disabled"
            }
        
        severity = threat_data.get("severity", "LOW")
        source_ip = threat_data.get("source_ip")
        user_id = threat_data.get("user_id")
        
        # Get recommended actions
        actions = self.auto_actions.get(severity, [ActionType.ALERT_SOC])
        
        # Execute actions
        results = []
        for action in actions:
            if manual_override:
                # Advisory mode - don't execute, just recommend
                results.append({
                    "action": action.value,
                    "status": "recommended",
                    "executed": False
                })
            else:
                # Auto mode - execute action
                result = await self._execute_action(
                    action, threat_data, source_ip, user_id
                )
                results.append(result)
        
        # Log response
        response_record = {
            "threat_id": threat_data.get("event_id"),
            "severity": severity,
            "actions_taken": results,
            "auto_executed": not manual_override,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await self._log_response(response_record)
        
        return {
            "threat_id": threat_data.get("event_id"),
            "severity": severity,
            "actions": results,
            "total_actions": len(results),
            "auto_executed": not manual_override,
            "timestamp": response_record["timestamp"]
        }
    
    async def _execute_action(
        self,
        action: ActionType,
        threat_data: Dict[str, Any],
        source_ip: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute a specific defensive action
        
        In production, this would integrate with:
        - Firewall APIs
        - Cloud provider APIs (AWS, Azure, GCP)
        - IAM systems
        - SIEM/SOAR platforms
        """
        try:
            # Simulate action execution
            if action == ActionType.BLOCK_IP:
                return await self._block_ip(source_ip)
            
            elif action == ActionType.QUARANTINE_USER:
                return await self._quarantine_user(user_id)
            
            elif action == ActionType.REVOKE_CREDENTIALS:
                return await self._revoke_credentials(user_id)
            
            elif action == ActionType.RATE_LIMIT:
                return await self._apply_rate_limit(source_ip)
            
            elif action == ActionType.ALERT_SOC:
                return await self._alert_soc(threat_data)
            
            elif action == ActionType.ISOLATE_SYSTEM:
                return await self._isolate_system(threat_data.get("system_id"))
            
            elif action == ActionType.CLOSE_PORT:
                return await self._close_port(threat_data.get("port"))
            
            elif action == ActionType.KILL_PROCESS:
                return await self._kill_process(threat_data.get("process_id"))
            
            else:
                return {
                    "action": action.value,
                    "status": "unknown_action",
                    "executed": False
                }
        
        except Exception as e:
            return {
                "action": action.value,
                "status": "failed",
                "error": str(e),
                "executed": False
            }
    
    async def _block_ip(self, ip: Optional[str]) -> Dict[str, Any]:
        """Block an IP address at the firewall"""
        if not ip:
            return {"action": "block_ip", "status": "failed", "error": "No IP provided"}
        
        # In production: Call firewall API
        # Example: await firewall_client.block_ip(ip)
        
        return {
            "action": "block_ip",
            "status": "success",
            "ip_address": ip,
            "executed": True,
            "message": f"IP {ip} blocked"
        }
    
    async def _quarantine_user(self, user_id: Optional[str]) -> Dict[str, Any]:
        """Quarantine a user account"""
        if not user_id:
            return {"action": "quarantine_user", "status": "failed", "error": "No user ID"}
        
        # In production: Disable user in IAM
        
        return {
            "action": "quarantine_user",
            "status": "success",
            "user_id": user_id,
            "executed": True,
            "message": f"User {user_id} quarantined"
        }
    
    async def _revoke_credentials(self, user_id: Optional[str]) -> Dict[str, Any]:
        """Revoke user credentials/tokens"""
        if not user_id:
            return {"action": "revoke_credentials", "status": "failed", "error": "No user ID"}
        
        # In production: Revoke tokens, force password reset
        
        return {
            "action": "revoke_credentials",
            "status": "success",
            "user_id": user_id,
            "executed": True,
            "message": f"Credentials revoked for {user_id}"
        }
    
    async def _apply_rate_limit(self, ip: Optional[str]) -> Dict[str, Any]:
        """Apply rate limiting"""
        if not ip:
            return {"action": "rate_limit", "status": "failed", "error": "No IP provided"}
        
        # In production: Update rate limit rules
        
        return {
            "action": "rate_limit",
            "status": "success",
            "ip_address": ip,
            "limit": "10 requests/minute",
            "executed": True
        }
    
    async def _alert_soc(self, threat_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send alert to SOC team"""
        # In production: Send to Slack, email, SIEM, etc.
        
        return {
            "action": "alert_soc",
            "status": "success",
            "channels": ["email", "slack"],
            "executed": True,
            "message": "SOC team alerted"
        }
    
    async def _isolate_system(self, system_id: Optional[str]) -> Dict[str, Any]:
        """Isolate a compromised system"""
        if not system_id:
            return {"action": "isolate_system", "status": "failed", "error": "No system ID"}
        
        # In production: Network isolation via cloud provider API
        
        return {
            "action": "isolate_system",
            "status": "success",
            "system_id": system_id,
            "executed": True
        }
    
    async def _close_port(self, port: Optional[int]) -> Dict[str, Any]:
        """Close a network port"""
        if not port:
            return {"action": "close_port", "status": "failed", "error": "No port specified"}
        
        # In production: Update security groups/firewall rules
        
        return {
            "action": "close_port",
            "status": "success",
            "port": port,
            "executed": True
        }
    
    async def _kill_process(self, process_id: Optional[str]) -> Dict[str, Any]:
        """Kill a malicious process"""
        if not process_id:
            return {"action": "kill_process", "status": "failed", "error": "No process ID"}
        
        # In production: Use agent to kill process
        
        return {
            "action": "kill_process",
            "status": "success",
            "process_id": process_id,
            "executed": True
        }
    
    async def _log_response(self, response_data: Dict[str, Any]):
        """Log prevention response to Supabase"""
        try:
            await supabase_client.insert("prevention_logs", {
                "threat_id": response_data.get("threat_id"),
                "severity": response_data.get("severity"),
                "actions_taken": response_data.get("actions_taken"),
                "auto_executed": response_data.get("auto_executed"),
                "created_at": response_data.get("timestamp")
            })
        except Exception as e:
            print(f"Error logging prevention response: {str(e)}")
    
    async def get_response_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get prevention response history"""
        try:
            history = await supabase_client.select(
                "prevention_logs",
                limit=limit,
                order_by="created_at.desc"
            )
            return history
        except Exception as e:
            print(f"Error fetching response history: {str(e)}")
            return []


# Global instance
threat_prevention = ThreatPrevention()
