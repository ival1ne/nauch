import time
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime
import threading


class MonitoringTester:
    
    def __init__(self):
        self.monitoring_results = []
        self.is_monitoring = False
        self.monitoring_thread = None
    
    def check_health(self, url: str, timeout: int = 5) -> Dict[str, Any]:
        try:
            start_time = time.time()
            response = requests.get(url, timeout=timeout)
            response_time = time.time() - start_time
            
            result = {
                "timestamp": datetime.now().isoformat(),
                "url": url,
                "status_code": response.status_code,
                "response_time": response_time,
                "is_healthy": 200 <= response.status_code < 300,
                "success": True
            }
            
            try:
                result["response_body"] = response.json()
            except:
                result["response_body"] = response.text[:500]
            
        except requests.exceptions.Timeout:
            result = {
                "timestamp": datetime.now().isoformat(),
                "url": url,
                "success": False,
                "is_healthy": False,
                "error": "Request timeout"
            }
        except requests.exceptions.RequestException as e:
            result = {
                "timestamp": datetime.now().isoformat(),
                "url": url,
                "success": False,
                "is_healthy": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
        
        self.monitoring_results.append(result)
        return result
    
    def monitor_endpoints(
        self,
        endpoints: List[str],
        interval: int = 60,
        duration: Optional[int] = None
    ) -> Dict[str, Any]:
        if self.is_monitoring:
            return {
                "success": False,
                "message": "Monitoring is already running"
            }
        
        self.is_monitoring = True
        start_time = time.time()
        
        def monitoring_loop():
            while self.is_monitoring:
                for endpoint in endpoints:
                    if not self.is_monitoring:
                        break
                    self.check_health(endpoint)
                
                if duration and (time.time() - start_time) >= duration:
                    self.is_monitoring = False
                    break
                
                if self.is_monitoring:
                    time.sleep(interval)
        
        self.monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        
        return {
            "success": True,
            "message": f"Monitoring started for {len(endpoints)} endpoints",
            "interval": interval,
            "duration": duration,
            "timestamp": datetime.now().isoformat()
        }
    
    def stop_monitoring(self) -> Dict[str, Any]:
        if not self.is_monitoring:
            return {
                "success": False,
                "message": "Monitoring is not running"
            }
        
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        return {
            "success": True,
            "message": "Monitoring stopped",
            "total_checks": len(self.monitoring_results),
            "timestamp": datetime.now().isoformat()
        }
    
    def get_monitoring_stats(self) -> Dict[str, Any]:
        if not self.monitoring_results:
            return {
                "total_checks": 0,
                "message": "No monitoring data available"
            }
        
        healthy_count = sum(1 for r in self.monitoring_results if r.get("is_healthy", False))
        unhealthy_count = len(self.monitoring_results) - healthy_count
        
        response_times = [
            r.get("response_time", 0) 
            for r in self.monitoring_results 
            if "response_time" in r
        ]
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        max_response_time = max(response_times) if response_times else 0
        min_response_time = min(response_times) if response_times else 0
        
        return {
            "total_checks": len(self.monitoring_results),
            "healthy_checks": healthy_count,
            "unhealthy_checks": unhealthy_count,
            "health_rate": healthy_count / len(self.monitoring_results) if self.monitoring_results else 0,
            "average_response_time": avg_response_time,
            "max_response_time": max_response_time,
            "min_response_time": min_response_time,
            "is_monitoring_active": self.is_monitoring,
            "timestamp": datetime.now().isoformat()
        }


def check_health_tool(url: str, timeout: int = 5) -> Dict[str, Any]:
    tester = MonitoringTester()
    return tester.check_health(url, timeout)
