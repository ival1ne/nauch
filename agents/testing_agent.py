"""
Agent for automated testing
"""
from typing import Dict, Optional, Callable
from .base_agent import SimpleAgent
from tools import (
    test_endpoint_tool,
    run_automated_tests_tool,
    check_health_tool,
    validate_json_schema_tool,
    check_performance_tool,
    compare_endpoints_tool,
    batch_test_tool,
    check_security_tool,
    compare_responses_tool,
    check_api_coverage_tool
)
from prompts.system_prompts import get_system_prompt


class TestingAgent(SimpleAgent):
    """Agent for automated testing"""
    
    def __init__(self, model_handler: Optional[Callable] = None):
        tools = {
            "test_endpoint": test_endpoint_tool,
            "run_automated_tests": run_automated_tests_tool,
            "check_health": check_health_tool,
            "validate_json_schema": validate_json_schema_tool,
            "check_performance": check_performance_tool,
            "compare_endpoints": compare_endpoints_tool,
            "batch_test": batch_test_tool,
            "check_security": check_security_tool,
            "compare_responses": compare_responses_tool,
            "check_api_coverage": check_api_coverage_tool
        }
        
        system_prompt = get_system_prompt("testing_agent")
        
        super().__init__(
            name="TestingAgent",
            system_prompt=system_prompt,
            tools=tools,
            model_handler=model_handler
        )
    
    def run_full_test_suite(self, test_config: Dict) -> Dict:
        """
        Run full test suite
        
        Args:
            test_config: Test configuration
                - endpoints: list of endpoints to test
                - test_files: list of test files
                - health_checks: list of URLs for health checks
        """
        results = {
            "endpoint_tests": [],
            "automated_tests": [],
            "health_checks": []
        }
        
        # Endpoint testing
        if "endpoints" in test_config:
            for endpoint_config in test_config["endpoints"]:
                result = self.execute_tool("test_endpoint", **endpoint_config)
                results["endpoint_tests"].append(result)
        
        # Automated tests
        if "test_files" in test_config:
            for test_file_config in test_config["test_files"]:
                result = self.execute_tool("run_automated_tests", **test_file_config)
                results["automated_tests"].append(result)
        
        # Health checks
        if "health_checks" in test_config:
            for health_check in test_config["health_checks"]:
                result = self.execute_tool("check_health", **health_check)
                results["health_checks"].append(result)
        
        return results


class EndpointTestingAgent(SimpleAgent):
    """Specialized agent for endpoint testing"""
    
    def __init__(self, model_handler: Optional[Callable] = None):
        tools = {
            "test_endpoint": test_endpoint_tool,
            "check_health": check_health_tool
        }
        
        system_prompt = get_system_prompt("endpoint_testing_agent")
        
        super().__init__(
            name="EndpointTestingAgent",
            system_prompt=system_prompt,
            tools=tools,
            model_handler=model_handler
        )
    
    def test_all_endpoints(self, endpoints: list, base_url: str = "") -> Dict:
        """
        Test all endpoints from list
        
        Args:
            endpoints: List of endpoint configurations
            base_url: Base URL
        """
        results = []
        for endpoint_config in endpoints:
            if "base_url" not in endpoint_config:
                endpoint_config["base_url"] = base_url
            result = self.execute_tool("test_endpoint", **endpoint_config)
            results.append(result)
        
        return {
            "total_tested": len(results),
            "successful": sum(1 for r in results if r.get("success", False)),
            "failed": sum(1 for r in results if not r.get("success", True)),
            "results": results
        }


class MonitoringAgent(SimpleAgent):
    """Agent for monitoring and health checking"""
    
    def __init__(self, model_handler: Optional[Callable] = None):
        from tools.monitoring_tester import MonitoringTester
        
        monitoring_tester = MonitoringTester()
        
        tools = {
            "check_health": check_health_tool,
            "monitor_endpoints": monitoring_tester.monitor_endpoints,
            "stop_monitoring": monitoring_tester.stop_monitoring,
            "get_monitoring_stats": monitoring_tester.get_monitoring_stats
        }
        
        system_prompt = get_system_prompt("monitoring_agent")
        
        super().__init__(
            name="MonitoringAgent",
            system_prompt=system_prompt,
            tools=tools,
            model_handler=model_handler
        )
        self.monitoring_tester = monitoring_tester
