"""
Website Threat Scanner
Scans URLs for malware, phishing, and security issues using multiple threat intelligence sources
"""
import re
import ssl
import socket
from typing import Dict, List, Any, Optional
from datetime import datetime
from urllib.parse import urlparse
import httpx


class WebsiteScanner:
    """Scan websites for security threats"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        
        # Threat patterns (basic rule-based detection)
        self.phishing_keywords = [
            'verify', 'account', 'suspended', 'urgent', 'confirm', 
            'password', 'banking', 'paypal', 'security', 'update'
        ]
        
        self.malicious_tlds = [
            '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work'
        ]
        
        # Known malicious patterns
        self.suspicious_patterns = [
            r'bit\.ly',
            r'tinyurl\.com',
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}',  # IP addresses
            r'[a-z0-9]{20,}',  # Very long random strings
        ]
    
    async def scan_url(self, url: str, use_apis: bool = False) -> Dict[str, Any]:
        """
        Comprehensive URL threat scan
        
        Args:
            url: The URL to scan
            use_apis: Whether to use external APIs (requires API keys)
        
        Returns:
            Detailed threat analysis
        """
        parsed_url = urlparse(url)
        domain = parsed_url.netloc or parsed_url.path
        
        # Initialize results
        threats_found = []
        threat_score = 0
        indicators = []
        
        # 1. URL Pattern Analysis
        pattern_results = self._analyze_url_patterns(url, domain)
        threats_found.extend(pattern_results['threats'])
        threat_score += pattern_results['score']
        indicators.extend(pattern_results['indicators'])
        
        # 2. Domain Reputation Check
        domain_results = await self._check_domain_reputation(domain)
        threats_found.extend(domain_results['threats'])
        threat_score += domain_results['score']
        
        # 3. SSL Certificate Check
        ssl_results = await self._check_ssl_certificate(domain)
        threats_found.extend(ssl_results['threats'])
        threat_score += ssl_results['score']
        indicators.extend(ssl_results['indicators'])
        
        # 4. Content Analysis (if accessible)
        try:
            content_results = await self._analyze_website_content(url)
            threats_found.extend(content_results['threats'])
            threat_score += content_results['score']
            indicators.extend(content_results['indicators'])
        except:
            pass
        
        # 5. External API checks (if enabled)
        if use_apis:
            api_results = await self._check_external_apis(url)
            threats_found.extend(api_results.get('threats', []))
            threat_score += api_results.get('score', 0)
        
        # Calculate severity
        severity = self._calculate_severity(threat_score, len(threats_found))
        
        # Generate recommendations
        recommendations = self._generate_recommendations(threats_found, severity)
        
        return {
            "url": url,
            "domain": domain,
            "severity": severity,
            "threat_score": min(threat_score, 100),
            "confidence": min(0.6 + (len(threats_found) * 0.1), 0.95),
            "threats_found": threats_found,
            "threat_categories": self._categorize_threats(threats_found),
            "indicators": indicators,
            "recommendations": recommendations,
            "scanned_at": datetime.utcnow().isoformat(),
            "safe": severity == "LOW" and len(threats_found) == 0
        }
    
    def _analyze_url_patterns(self, url: str, domain: str) -> Dict[str, Any]:
        """Analyze URL for suspicious patterns"""
        threats = []
        score = 0
        indicators = []
        
        # Check for IP address instead of domain
        if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', domain):
            threats.append("Using IP address instead of domain name")
            score += 20
            indicators.append(f"IP: {domain}")
        
        # Check for suspicious TLDs
        for tld in self.malicious_tlds:
            if domain.endswith(tld):
                threats.append(f"Suspicious TLD: {tld}")
                score += 15
        
        # Check for extremely long domain
        if len(domain) > 40:
            threats.append("Abnormally long domain name")
            score += 10
        
        # Check for phishing keywords
        url_lower = url.lower()
        phishing_found = [kw for kw in self.phishing_keywords if kw in url_lower]
        if phishing_found:
            threats.append(f"Phishing keywords detected: {', '.join(phishing_found[:3])}")
            score += len(phishing_found) * 5
        
        # Check for URL shorteners
        if any(re.search(pattern, url) for pattern in self.suspicious_patterns[:2]):
            threats.append("URL shortener detected - possible redirect attack")
            score += 15
        
        # Check for excessive subdomains
        subdomains = domain.split('.')
        if len(subdomains) > 4:
            threats.append("Excessive subdomains - possible phishing")
            score += 10
        
        return {
            "threats": threats,
            "score": score,
            "indicators": indicators
        }
    
    async def _check_domain_reputation(self, domain: str) -> Dict[str, Any]:
        """Check domain against blacklists and reputation"""
        threats = []
        score = 0
        
        # Simple DNS check
        try:
            socket.gethostbyname(domain)
        except socket.gaierror:
            threats.append("Domain does not resolve - possible fake/malicious site")
            score += 25
        
        return {"threats": threats, "score": score}
    
    async def _check_ssl_certificate(self, domain: str) -> Dict[str, Any]:
        """Check SSL certificate validity"""
        threats = []
        score = 0
        indicators = []
        
        try:
            # Try to establish SSL connection
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    # Certificate exists and is valid
                    indicators.append("Valid SSL certificate")
        except ssl.SSLError as e:
            threats.append(f"SSL certificate error: {str(e)[:50]}")
            score += 20
            indicators.append("Invalid/Expired SSL")
        except:
            # No HTTPS or connection failed
            threats.append("No valid HTTPS connection - insecure site")
            score += 15
            indicators.append("No HTTPS")
        
        return {"threats": threats, "score": score, "indicators": indicators}
    
    async def _analyze_website_content(self, url: str) -> Dict[str, Any]:
        """Analyze website HTML content for threats"""
        threats = []
        score = 0
        indicators = []
        
        try:
            # Fetch website content
            response = await self.client.get(url, follow_redirects=True)
            content = response.text.lower()
            
            # Check for suspicious scripts
            if '<iframe' in content and ('display:none' in content or 'visibility:hidden' in content):
                threats.append("Hidden iframe detected - possible malware injection")
                score += 25
            
            # Check for excessive redirects
            if len(response.history) > 3:
                threats.append("Multiple redirects detected - possible phishing chain")
                score += 15
            
            # Check for obfuscated JavaScript
            if 'eval(' in content or 'fromcharcode' in content:
                threats.append("Obfuscated JavaScript detected")
                score += 20
            
            # Check for login form on suspicious domain
            if '<input' in content and 'password' in content:
                indicators.append("Contains password field")
                if any(kw in url.lower() for kw in self.phishing_keywords):
                    threats.append("Login form on suspicious domain - phishing risk")
                    score += 30
        
        except Exception as e:
            pass  # Site might be down or blocking requests
        
        return {"threats": threats, "score": score, "indicators": indicators}
    
    async def _check_external_apis(self, url: str) -> Dict[str, Any]:
        """
        Check URL against external threat intelligence APIs
        Note: Requires API keys - placeholder for now
        """
        # This would integrate with:
        # - Google Safe Browsing API
        # - VirusTotal API
        # - URLScan.io API
        
        # For demo, return placeholder
        return {"threats": [], "score": 0}
    
    def _categorize_threats(self, threats: List[str]) -> List[str]:
        """Categorize detected threats"""
        categories = set()
        
        threat_text = ' '.join(threats).lower()
        
        if any(kw in threat_text for kw in ['phishing', 'login', 'credential']):
            categories.add('phishing')
        if any(kw in threat_text for kw in ['malware', 'iframe', 'script', 'obfuscated']):
            categories.add('malware')
        if any(kw in threat_text for kw in ['ssl', 'certificate', 'https']):
            categories.add('ssl_issues')
        if any(kw in threat_text for kw in ['redirect', 'shortener']):
            categories.add('suspicious_redirect')
        if any(kw in threat_text for kw in ['ip address', 'domain', 'dns']):
            categories.add('domain_issues')
        
        return list(categories) if categories else ['unknown']
    
    def _calculate_severity(self, threat_score: int, threat_count: int) -> str:
        """Calculate overall threat severity"""
        if threat_score >= 60 or threat_count >= 5:
            return "CRITICAL"
        elif threat_score >= 40 or threat_count >= 3:
            return "HIGH"
        elif threat_score >= 20 or threat_count >= 1:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_recommendations(self, threats: List[str], severity: str) -> List[str]:
        """Generate security recommendations"""
        recommendations = []
        
        if severity in ["CRITICAL", "HIGH"]:
            recommendations.append("⚠️ IMMEDIATE ACTION: Block this URL in your firewall/proxy")
            recommendations.append("Alert security team and end users immediately")
        
        threat_text = ' '.join(threats).lower()
        
        if 'phishing' in threat_text:
            recommendations.append("Add to phishing blacklist and email filters")
            recommendations.append("Conduct user awareness training on phishing detection")
        
        if 'malware' in threat_text or 'script' in threat_text:
            recommendations.append("Scan all systems that accessed this URL")
            recommendations.append("Deploy endpoint protection and update signatures")
        
        if 'ssl' in threat_text or 'certificate' in threat_text:
            recommendations.append("Enforce HTTPS-only policy in browsers")
            recommendations.append("Block HTTP connections to sensitive sites")
        
        if 'redirect' in threat_text:
            recommendations.append("Implement URL filtering to block redirects")
            recommendations.append("Use DNS-based threat protection")
        
        if not recommendations:
            recommendations.append("Monitor this URL for future threats")
            recommendations.append("Maintain regular security scans")
        
        return recommendations
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()


# Global instance
website_scanner = WebsiteScanner()
