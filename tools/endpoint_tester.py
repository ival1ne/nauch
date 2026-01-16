"""
Tool for testing API endpoints
"""
import requests
import json
from typing import Dict, List, Optional, Any
from datetime import datetime


class EndpointTester:
    """Class for testing API endpoints"""
    
    def __init__(self, base_url: str = "", timeout: int = 10):
        self.base_url = base_url
        self.timeout = timeout
        self.test_results = []
    
    def test_endpoint(
        self,
        method: str,
        endpoint: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        data: Optional[Any] = None,
        json_data: Optional[Dict] = None,
        expected_status: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Test endpoint
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: Endpoint path
            headers: HTTP headers
            params: Query parameters
            data: Request body (for form-data)
            json_data: JSON request body
            expected_status: Expected status code
            
        Returns:
            Test result
        """
        url = f"{self.base_url}{endpoint}" if self.base_url else endpoint
        
        try:
            response = requests.request(
                method=method.upper(),
                url=url,
                headers=headers or {},
                params=params,
                data=data,
                json=json_data,
                timeout=self.timeout
            )
            
            result = {
                "timestamp": datetime.now().isoformat(),
                "method": method.upper(),
                "endpoint": endpoint,
                "status_code": response.status_code,
                "response_time": response.elapsed.total_seconds(),
                "headers": dict(response.headers),
                "success": True,
                "expected_status": expected_status,
                "status_match": response.status_code == expected_status if expected_status else None
            }
            
            try:
                result["response_body"] = response.json()
            except:
                result["response_body"] = response.text
                result["response_body_type"] = "text"
            
            if expected_status and response.status_code != expected_status:
                result["success"] = False
                result["error"] = f"Expected status {expected_status}, got {response.status_code}"
            
        except requests.exceptions.RequestException as e:
            result = {
                "timestamp": datetime.now().isoformat(),
                "method": method.upper(),
                "endpoint": endpoint,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
        
        self.test_results.append(result)
        return result
    
    def test_multiple_endpoints(self, endpoints: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Test multiple endpoints
        
        Args:
            endpoints: List of dictionaries with parameters for each endpoint
            
        Returns:
            List of test results
        """
        results = []
        for endpoint_config in endpoints:
            result = self.test_endpoint(**endpoint_config)
            results.append(result)
        return results
    
    def get_test_summary(self) -> Dict[str, Any]:
        """Return summary of all tests"""
        if not self.test_results:
            return {"total": 0, "message": "No tests executed"}
        
        total = len(self.test_results)
        successful = sum(1 for r in self.test_results if r.get("success", False))
        failed = total - successful
        
        avg_response_time = sum(
            r.get("response_time", 0) for r in self.test_results 
            if "response_time" in r
        ) / total if total > 0 else 0
        
        return {
            "total_tests": total,
            "successful": successful,
            "failed": failed,
            "success_rate": successful / total if total > 0 else 0,
            "average_response_time": avg_response_time,
            "timestamp": datetime.now().isoformat()
        }


def test_endpoint_tool(
    method: str,
    endpoint: str,
    base_url: str = "",
    headers: Optional[Dict] = None,
    params: Optional[Dict] = None,
    json_data: Optional[Dict] = None,
    expected_status: Optional[int] = None
) -> Dict[str, Any]:
    """
    Wrapper function for use in agents
    """
    tester = EndpointTester(base_url=base_url)
    return tester.test_endpoint(
        method=method,
        endpoint=endpoint,
        headers=headers,
        params=params,
        json_data=json_data,
        expected_status=expected_status
    )

