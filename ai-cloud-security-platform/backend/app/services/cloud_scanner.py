"""
Cloud Platform Security Scanner
Scans AWS, Azure, and GCP for security misconfigurations and threats
"""
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import httpx


class CloudScanner:
    """Scan cloud platforms for security issues"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        
        # Security checks for each platform
        self.aws_checks = [
            "Public S3 Buckets",
            "Overly Permissive IAM Policies",
            "Unencrypted EBS Volumes",
            "Security Groups with 0.0.0.0/0",
            "Disabled CloudTrail Logging",
            "Unused Access Keys",
            "EC2 Instances without IMDSv2",
            "RDS Snapshots Public Access"
        ]
        
        self.azure_checks = [
            "Storage Accounts Public Access",
            "Network Security Groups Too Permissive",
            "Key Vault Soft Delete Disabled",
            "SQL Server Firewall Rules 0.0.0.0/0",
            "Azure AD Legacy Authentication",
            "Unencrypted Managed Disks",
            "Missing Security Center Policies",
            "Disabled Activity Logging"
        ]
        
        self.gcp_checks = [
            "Public Cloud Storage Buckets",
            "Overly Broad IAM Bindings",
            "Firewall Rules Allow All IPs",
            "Disabled Cloud Logging",
            "Unencrypted Persistent Disks",
            "Default Service Accounts Usage",
            "Compute Instances External IPs",
            "Missing VPC Flow Logs"
        ]
    
    async def scan_cloud_platform(
        self, 
        platform: str,
        credentials: Optional[Dict[str, str]] = None,
        simulate: bool = True
    ) -> Dict[str, Any]:
        """
        Scan a cloud platform for security issues
        
        Args:
            platform: Cloud platform (aws, azure, gcp)
            credentials: Cloud credentials (optional for simulation)
            simulate: Use simulated data for demo (default: True)
        
        Returns:
            Comprehensive security scan results
        """
        platform = platform.lower()
        
        if platform not in ['aws', 'azure', 'gcp']:
            raise ValueError(f"Unsupported platform: {platform}. Use: aws, azure, or gcp")
        
        # For demo, use simulated scan
        if simulate or not credentials:
            return await self._simulate_cloud_scan(platform)
        else:
            # Real cloud scanning would go here
            return await self._real_cloud_scan(platform, credentials)
    
    async def _simulate_cloud_scan(self, platform: str) -> Dict[str, Any]:
        """Simulate cloud platform security scan"""
        
        # Simulate scanning delay
        await asyncio.sleep(1.5)
        
        if platform == 'aws':
            findings = await self._generate_aws_findings()
        elif platform == 'azure':
            findings = await self._generate_azure_findings()
        else:  # gcp
            findings = await self._generate_gcp_findings()
        
        # Calculate overall metrics
        critical = sum(1 for f in findings if f['severity'] == 'CRITICAL')
        high = sum(1 for f in findings if f['severity'] == 'HIGH')
        medium = sum(1 for f in findings if f['severity'] == 'MEDIUM')
        low = sum(1 for f in findings if f['severity'] == 'LOW')
        
        total_issues = len(findings)
        compliance_score = max(0, 100 - (critical * 20 + high * 10 + medium * 5 + low * 2))
        
        # Determine overall severity
        if critical > 0:
            overall_severity = "CRITICAL"
        elif high > 2:
            overall_severity = "HIGH"
        elif medium > 5:
            overall_severity = "MEDIUM"
        else:
            overall_severity = "LOW"
        
        return {
            "platform": platform.upper(),
            "scan_type": "security_audit",
            "severity": overall_severity,
            "compliance_score": compliance_score,
            "total_findings": total_issues,
            "findings_breakdown": {
                "critical": critical,
                "high": high,
                "medium": medium,
                "low": low
            },
            "findings": findings,
            "recommendations": self._generate_recommendations(platform, findings),
            "resources_scanned": self._get_resources_scanned(platform),
            "scanned_at": datetime.utcnow().isoformat(),
            "scan_duration": "1.5s"
        }
    
    async def _generate_aws_findings(self) -> List[Dict]:
        """Generate simulated AWS security findings"""
        return [
            {
                "id": "aws-s3-001",
                "resource": "s3://company-data-backup",
                "issue": "Public S3 Bucket Detected",
                "severity": "CRITICAL",
                "description": "S3 bucket is publicly accessible allowing unauthorized data access",
                "remediation": "Remove public access and enable bucket encryption"
            },
            {
                "id": "aws-iam-002",
                "resource": "iam:policy/admin-access",
                "issue": "Overly Permissive IAM Policy",
                "severity": "HIGH",
                "description": "IAM policy grants * permissions on all resources",
                "remediation": "Apply principle of least privilege"
            },
            {
                "id": "aws-sg-003",
                "resource": "sg-0123456789abcdef0",
                "issue": "Security Group Allows All Traffic",
                "severity": "HIGH",
                "description": "Security group allows inbound traffic from 0.0.0.0/0 on all ports",
                "remediation": "Restrict to specific IPs and ports"
            },
            {
                "id": "aws-ebs-004",
                "resource": "vol-0a1b2c3d4e5f6",
                "issue": "Unencrypted EBS Volume",
                "severity": "MEDIUM",
                "description": "EBS volume storing sensitive data is not encrypted",
                "remediation": "Enable EBS encryption by default"
            },
            {
                "id": "aws-ct-005",
                "resource": "cloudtrail:default",
                "issue": "CloudTrail Logging Disabled",
                "severity": "HIGH",
                "description": "CloudTrail is not enabled for audit logging",
                "remediation": "Enable CloudTrail in all regions"
            }
        ]
    
    async def _generate_azure_findings(self) -> List[Dict]:
        """Generate simulated Azure security findings"""
        return [
            {
                "id": "az-storage-001",
                "resource": "storageaccount123",
                "issue": "Storage Account Public Access",
                "severity": "CRITICAL",
                "description": "Storage account allows public blob access",
                "remediation": "Disable public blob access and use private endpoints"
            },
            {
                "id": "az-nsg-002",
                "resource": "nsg-prod-web",
                "issue": "NSG Rule Too Permissive",
                "severity": "HIGH",
                "description": "Network Security Group allows RDP from any source",
                "remediation": "Restrict RDP access to specific management IPs"
            },
            {
                "id": "az-sql-003",
                "resource": "sqlserver-prod",
                "issue": "SQL Server Firewall Open",
                "severity": "CRITICAL",
                "description": "SQL Server allows connections from 0.0.0.0-255.255.255.255",
                "remediation": "Configure firewall rules for specific IPs only"
            },
            {
                "id": "az-vm-004",
                "resource": "vm-web-01",
                "issue": "VM Disk Encryption Disabled",
                "severity": "MEDIUM",
                "description": "Virtual machine disk is not encrypted",
                "remediation": "Enable Azure Disk Encryption"
            }
        ]
    
    async def _generate_gcp_findings(self) -> List[Dict]:
        """Generate simulated GCP security findings"""
        return [
            {
                "id": "gcp-gcs-001",
                "resource": "gs://company-backups",
                "issue": "Public Cloud Storage Bucket",
                "severity": "CRITICAL",
                "description": "Storage bucket has allUsers permission",
                "remediation": "Remove allUsers and allAuthenticatedUsers permissions"
            },
            {
                "id": "gcp-fw-002",
                "resource": "firewall-rule-allow-all",
                "issue": "Firewall Rule Allows All IPs",
                "severity": "HIGH",
                "description": "Firewall rule allows traffic from 0.0.0.0/0 on SSH port",
                "remediation": "Limit source IP ranges to trusted networks"
            },
            {
                "id": "gcp-iam-003",
                "resource": "project-123456",
                "issue": "Overly Broad IAM Bindings",
                "severity": "HIGH",
                "description": "Service account has Owner role on project",
                "remediation": "Grant specific roles instead of Owner"
            },
            {
                "id": "gcp-compute-004",
                "resource": "instance-web-1",
                "issue": "Compute Instance Using Default SA",
                "severity": "MEDIUM",
                "description": "Instance uses default service account with editor permissions",
                "remediation": "Create custom service account with minimal permissions"
            }
        ]
    
    def _generate_recommendations(self, platform: str, findings: List[Dict]) -> List[str]:
        """Generate security recommendations based on findings"""
        recommendations = []
        
        # Critical findings recommendations
        critical_count = sum(1 for f in findings if f['severity'] == 'CRITICAL')
        if critical_count > 0:
            recommendations.append(f"🚨 URGENT: Fix {critical_count} critical security issues immediately")
            recommendations.append("Implement emergency access restrictions until issues are resolved")
        
        # Platform-specific recommendations
        if platform == 'aws':
            recommendations.extend([
                "Enable AWS GuardDuty for threat detection",
                "Configure AWS Security Hub for centralized security",
                "Implement AWS Config rules for compliance monitoring",
                "Use AWS Organizations for multi-account governance"
            ])
        elif platform == 'azure':
            recommendations.extend([
                "Enable Microsoft Defender for Cloud",
                "Configure Azure Policy for compliance enforcement",
                "Implement Azure Sentinel for SIEM capabilities",
                "Use Azure Blueprints for standardized deployments"
            ])
        else:  # gcp
            recommendations.extend([
                "Enable Security Command Center Premium",
                "Configure Organization Policy constraints",
                "Implement VPC Service Controls for data protection",
                "Use Cloud Asset Inventory for visibility"
            ])
        
        # General best practices
        recommendations.extend([
            "Implement multi-factor authentication (MFA) for all users",
            "Enable encryption at rest and in transit",
            "Regular security audits and penetration testing",
            "Maintain up-to-date patch management"
        ])
        
        return recommendations[:8]  # Return top 8 recommendations
    
    def _get_resources_scanned(self, platform: str) -> Dict[str, int]:
        """Get count of resources scanned"""
        if platform == 'aws':
            return {
                "EC2 Instances": 12,
                "S3 Buckets": 8,
                "IAM Users": 25,
                "Security Groups": 15,
                "RDS Instances": 4,
                "Lambda Functions": 32
            }
        elif platform == 'azure':
            return {
                "Virtual Machines": 10,
                "Storage Accounts": 6,
                "Network Security Groups": 8,
                "SQL Databases": 3,
                "Key Vaults": 2,
                "App Services": 7
            }
        else:  # gcp
            return {
                "Compute Instances": 9,
                "Cloud Storage Buckets": 5,
                "IAM Policies": 18,
                "Firewall Rules": 12,
                "Cloud SQL Instances": 3,
                "Cloud Functions": 15
            }
    
    async def _real_cloud_scan(self, platform: str, credentials: Dict) -> Dict[str, Any]:
        """
        Perform real cloud platform scanning
        This would integrate with actual cloud APIs
        """
        # This is a placeholder for real cloud scanning
        # In production, you would:
        # 1. Authenticate with cloud provider using credentials
        # 2. Use boto3 (AWS), azure-sdk (Azure), or google-cloud (GCP)
        # 3. Enumerate resources and check security configurations
        # 4. Generate findings based on real data
        
        raise NotImplementedError("Real cloud scanning requires cloud credentials and SDK integration")
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()


# Global instance
cloud_scanner = CloudScanner()
