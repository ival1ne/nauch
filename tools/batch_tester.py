"""
Tool for batch testing multiple endpoints
"""
import requests
from typing import Dict, Any, List
from datetime import datetime


class BatchTester:
    """Class for batch testing multiple endpoints"""
    
    def batch_test(
        self,
        endpoints: List[Dict[str, Any]],
        base_url: str = "",
        timeout: int = 10
    ) -> Dict[str, Any]:
        """
        Test multiple endpoints in batch
        
        Args:
            endpoints: List of endpoint configurations
                Each dict should have: endpoint, method, headers, params, json_data, etc.
            base_url: Base URL (if endpoints are relative)
            timeout: Request timeout
            
        Returns:
            Batch test results
        """
        results = []
        successful = 0
        failed = 0
        
        for i, endpoint_config in enumerate(endpoints):
            try:
                endpoint = endpoint_config.get("endpoint", "")
                method = endpoint_config.get("method", "GET").upper()
                
                # Build full URL
                if base_url and not endpoint.startswith("http"):
                    full_url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
                else:
                    full_url = endpoint
                
                method_func = getattr(requests, method.lower(), requests.get)
                
                # Prepare request parameters
                request_kwargs = {
                    "timeout": timeout,
                    "headers": endpoint_config.get("headers"),
                    "params": endpoint_config.get("params"),
                    "json": endpoint_config.get("json_data")
                }
                request_kwargs = {k: v for k, v in request_kwargs.items() if v is not None}
                
                # Make request
                response = method_func(full_url, **request_kwargs)
                
                result = {
                    "index": i + 1,
                    "endpoint": full_url,
                    "method": method,
                    "status_code": response.status_code,
                    "response_time": response.elapsed.total_seconds(),
                    "success": 200 <= response.status_code < 300,
                    "response_size": len(response.content)
                }
                
                if endpoint_config.get("expected_status"):
                    result["expected_status"] = endpoint_config["expected_status"]
                    result["status_match"] = response.status_code == endpoint_config["expected_status"]
                
                results.append(result)
                
                if result["success"]:
                    successful += 1
                else:
                    failed += 1
                    
            except Exception as e:
                results.append({
                    "index": i + 1,
                    "endpoint": endpoint_config.get("endpoint", "unknown"),
                    "method": endpoint_config.get("method", "GET"),
                    "success": False,
                    "error": str(e),
                    "error_type": type(e).__name__
                })
                failed += 1
        
        return {
            "timestamp": datetime.now().isoformat(),
            "total_tested": len(endpoints),
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / len(endpoints) * 100) if endpoints else 0,
            "results": results
        }


def batch_test_tool(
    endpoints: List[Dict[str, Any]],
    base_url: str = "",
    timeout: int = 10
) -> Dict[str, Any]:
    """
    Wrapper function for batch testing in agents
    
    Args:
        endpoints: List of endpoint configurations
        base_url: Base URL
        timeout: Request timeout
        
    Returns:
        Batch test results
    """
    tester = BatchTester()
    return tester.batch_test(endpoints, base_url, timeout)

