"""
Tool for comparing API responses
"""
import requests
import json
from typing import Dict, Any, Optional
from datetime import datetime
from difflib import unified_diff


class ResponseDiff:
    """Class for comparing API responses"""
    
    def compare_responses(
        self,
        endpoint: str,
        method: str = "GET",
        base_url: str = "",
        compare_with: Optional[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Compare API response with expected or previous response
        
        Args:
            endpoint: Endpoint URL
            method: HTTP method
            base_url: Base URL (if endpoint is relative)
            compare_with: Response to compare with (dict with keys: status_code, headers, body)
            **kwargs: Additional request parameters
            
        Returns:
            Comparison result
        """
        try:
            # Build full URL
            if base_url and not endpoint.startswith("http"):
                full_url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
            else:
                full_url = endpoint
            
            method_func = getattr(requests, method.lower(), requests.get)
            response = method_func(full_url, timeout=10, **kwargs)
            
            current_response = {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response.text,
                "size": len(response.content)
            }
            
            comparison = {
                "timestamp": datetime.now().isoformat(),
                "endpoint": full_url,
                "method": method,
                "current_response": current_response,
                "comparison": {}
            }
            
            if compare_with:
                # Compare status codes
                comparison["comparison"]["status_code"] = {
                    "current": current_response["status_code"],
                    "expected": compare_with.get("status_code"),
                    "match": current_response["status_code"] == compare_with.get("status_code")
                }
                
                # Compare headers
                expected_headers = compare_with.get("headers", {})
                header_diff = {}
                for key in set(list(current_response["headers"].keys()) + list(expected_headers.keys())):
                    current_val = current_response["headers"].get(key)
                    expected_val = expected_headers.get(key)
                    if current_val != expected_val:
                        header_diff[key] = {
                            "current": current_val,
                            "expected": expected_val
                        }
                
                comparison["comparison"]["headers"] = {
                    "match": len(header_diff) == 0,
                    "differences": header_diff
                }
                
                # Compare body
                expected_body = compare_with.get("body", "")
                body_match = current_response["body"] == expected_body
                
                comparison["comparison"]["body"] = {
                    "match": body_match,
                    "size_difference": abs(len(current_response["body"]) - len(expected_body))
                }
                
                if not body_match:
                    # Generate diff
                    diff_lines = list(unified_diff(
                        expected_body.splitlines(keepends=True),
                        current_response["body"].splitlines(keepends=True),
                        fromfile="expected",
                        tofile="current",
                        lineterm=""
                    ))
                    comparison["comparison"]["body"]["diff"] = "".join(diff_lines[:50])  # Limit diff size
                
                # Overall match
                comparison["comparison"]["overall_match"] = (
                    comparison["comparison"]["status_code"]["match"] and
                    comparison["comparison"]["headers"]["match"] and
                    comparison["comparison"]["body"]["match"]
                )
            else:
                comparison["comparison"]["note"] = "No comparison target provided. Showing current response only."
            
            comparison["success"] = True
            return comparison
            
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "endpoint": endpoint,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }


def compare_responses_tool(
    endpoint: str,
    method: str = "GET",
    base_url: str = "",
    compare_with: Optional[Dict] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Wrapper function for response comparison in agents
    
    Args:
        endpoint: Endpoint URL
        method: HTTP method
        base_url: Base URL
        compare_with: Response to compare with
        **kwargs: Additional parameters
        
    Returns:
        Comparison result
    """
    diff = ResponseDiff()
    return diff.compare_responses(endpoint, method, base_url, compare_with, **kwargs)

