"""
Tool for comparing API endpoints
"""
import requests
from typing import Dict, Any, Optional
from datetime import datetime


class EndpointComparator:
    """Class for comparing API endpoints"""
    
    def compare_endpoints(
        self,
        endpoint1: str,
        endpoint2: str,
        method: str = "GET",
        base_url: str = "",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Compare two API endpoints
        
        Args:
            endpoint1: First endpoint URL
            endpoint2: Second endpoint URL
            method: HTTP method (GET, POST, PUT, DELETE)
            base_url: Base URL (if endpoints are relative)
            **kwargs: Additional request parameters
            
        Returns:
            Comparison result
        """
        try:
            # Build full URLs
            if base_url and not endpoint1.startswith("http"):
                url1 = f"{base_url.rstrip('/')}/{endpoint1.lstrip('/')}"
            else:
                url1 = endpoint1
                
            if base_url and not endpoint2.startswith("http"):
                url2 = f"{base_url.rstrip('/')}/{endpoint2.lstrip('/')}"
            else:
                url2 = endpoint2
            
            method_func = getattr(requests, method.lower(), requests.get)
            
            # Make requests
            response1 = method_func(url1, timeout=10, **kwargs)
            response2 = method_func(url2, timeout=10, **kwargs)
            
            # Compare responses
            comparison = {
                "timestamp": datetime.now().isoformat(),
                "endpoint1": url1,
                "endpoint2": url2,
                "method": method,
                "comparison": {
                    "status_codes": {
                        "endpoint1": response1.status_code,
                        "endpoint2": response2.status_code,
                        "match": response1.status_code == response2.status_code
                    },
                    "response_times": {
                        "endpoint1": response1.elapsed.total_seconds(),
                        "endpoint2": response2.elapsed.total_seconds(),
                        "difference": abs(response1.elapsed.total_seconds() - response2.elapsed.total_seconds())
                    },
                    "response_sizes": {
                        "endpoint1": len(response1.content),
                        "endpoint2": len(response2.content),
                        "difference": abs(len(response1.content) - len(response2.content))
                    },
                    "headers_match": response1.headers == response2.headers,
                    "content_match": response1.content == response2.content
                },
                "success": True
            }
            
            return comparison
            
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "endpoint1": endpoint1,
                "endpoint2": endpoint2,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }


def compare_endpoints_tool(
    endpoint1: str,
    endpoint2: str,
    method: str = "GET",
    base_url: str = "",
    **kwargs
) -> Dict[str, Any]:
    """
    Wrapper function for comparing endpoints in agents
    
    Args:
        endpoint1: First endpoint URL
        endpoint2: Second endpoint URL
        method: HTTP method
        base_url: Base URL
        **kwargs: Additional parameters
        
    Returns:
        Comparison result
    """
    comparator = EndpointComparator()
    return comparator.compare_endpoints(endpoint1, endpoint2, method, base_url, **kwargs)

