"""
Tool for checking API security
"""
import requests
from typing import Dict, Any, Optional, List
from datetime import datetime
import ssl


class SecurityChecker:
    """Class for checking API security"""
    
    def check_security(
        self,
        endpoint: str,
        method: str = "GET",
        base_url: str = "",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Check security aspects of API endpoint
        
        Args:
            endpoint: Endpoint URL
            method: HTTP method
            base_url: Base URL (if endpoint is relative)
            **kwargs: Additional request parameters
            
        Returns:
            Security check result
        """
        try:
            # Build full URL
            if base_url and not endpoint.startswith("http"):
                full_url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
            else:
                full_url = endpoint
            
            security_checks = {
                "timestamp": datetime.now().isoformat(),
                "endpoint": full_url,
                "method": method,
                "checks": {}
            }
            
            # Check HTTPS
            security_checks["checks"]["uses_https"] = full_url.startswith("https://")
            
            # Check SSL certificate (if HTTPS)
            if full_url.startswith("https://"):
                try:
                    response = requests.get(full_url, timeout=5, verify=True)
                    security_checks["checks"]["ssl_valid"] = True
                except requests.exceptions.SSLError:
                    security_checks["checks"]["ssl_valid"] = False
                except:
                    security_checks["checks"]["ssl_valid"] = None
            
            # Make request to check headers
            method_func = getattr(requests, method.lower(), requests.get)
            response = method_func(full_url, timeout=10, **kwargs)
            
            headers = response.headers
            
            # Check security headers
            security_checks["checks"]["security_headers"] = {
                "has_cors": "Access-Control-Allow-Origin" in headers,
                "has_csp": "Content-Security-Policy" in headers,
                "has_hsts": "Strict-Transport-Security" in headers,
                "has_x_frame_options": "X-Frame-Options" in headers,
                "has_x_content_type_options": "X-Content-Type-Options" in headers,
                "has_x_xss_protection": "X-XSS-Protection" in headers
            }
            
            # Check for sensitive data in response
            sensitive_keywords = ["password", "token", "secret", "key", "api_key"]
            response_text = response.text.lower()
            found_sensitive = [kw for kw in sensitive_keywords if kw in response_text]
            
            security_checks["checks"]["sensitive_data_exposure"] = {
                "found_keywords": found_sensitive,
                "has_exposure": len(found_sensitive) > 0
            }
            
            # Calculate security score
            score = 0
            max_score = 10
            
            if security_checks["checks"]["uses_https"]:
                score += 3
            if security_checks["checks"].get("ssl_valid"):
                score += 2
            
            security_headers = security_checks["checks"]["security_headers"]
            score += sum([
                1 if security_headers["has_csp"] else 0,
                1 if security_headers["has_hsts"] else 0,
                1 if security_headers["has_x_frame_options"] else 0,
                1 if security_headers["has_x_content_type_options"] else 0,
                1 if not security_checks["checks"]["sensitive_data_exposure"]["has_exposure"] else 0
            ])
            
            security_checks["security_score"] = score
            security_checks["security_score_max"] = max_score
            security_checks["security_rating"] = (
                "excellent" if score >= 8 else
                "good" if score >= 6 else
                "fair" if score >= 4 else
                "poor"
            )
            
            security_checks["success"] = True
            return security_checks
            
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "endpoint": endpoint,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }


def check_security_tool(
    endpoint: str,
    method: str = "GET",
    base_url: str = "",
    **kwargs
) -> Dict[str, Any]:
    """
    Wrapper function for security checking in agents
    
    Args:
        endpoint: Endpoint URL
        method: HTTP method
        base_url: Base URL
        **kwargs: Additional parameters
        
    Returns:
        Security check result
    """
    checker = SecurityChecker()
    return checker.check_security(endpoint, method, base_url, **kwargs)

