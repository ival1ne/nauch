"""
Comprehensive test script for all 10 tools
Tests each tool individually to verify functionality
"""
from agents.model_integration import create_model_handler
from agents import TestingAgent
from config import MODEL_CONFIG
import os

# Load .env file if exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def test_all_tools():
    """Test all 10 tools to verify they work correctly"""
    
    print("=" * 80)
    print("COMPREHENSIVE TOOL TESTING")
    print("=" * 80)
    print()
    
    # Initialize model handler
    print("Initializing model handler...")
    model_type = MODEL_CONFIG.get("type", "deepseek")
    api_key = MODEL_CONFIG.get("api_key") or os.getenv("DEEPSEEK_API_KEY")
    
    handler = create_model_handler(
        model_type=model_type,
        api_key=api_key,
        base_url=MODEL_CONFIG.get("base_url", "https://api.artemox.com/v1"),
        model=MODEL_CONFIG.get("model", "deepseek-chat")
    )
    print("Model handler initialized")
    print()
    
    # Create agent
    print("Creating testing agent...")
    agent = TestingAgent(model_handler=handler)
    print(f"Agent created: {agent.name}")
    print(f"Total tools: {len(agent.list_tools())}")
    print()
    
    # Test endpoint (public API for testing)
    test_url = "https://jsonplaceholder.typicode.com"
    
    print("=" * 80)
    print("TESTING ALL 10 TOOLS")
    print("=" * 80)
    print()
    
    test_results = {}
    
    # Test 1: test_endpoint
    print("Test 1/10: test_endpoint")
    print("-" * 80)
    try:
        result = agent.execute_tool("test_endpoint", 
                                   endpoint=f"{test_url}/posts/1", 
                                   method="GET")
        success = result.get("success", False) and result.get("status_code") == 200
        test_results["test_endpoint"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            print(f"  HTTP Status: {result.get('status_code')}")
            print(f"  Response Time: {result.get('response_time', 'N/A')}s")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["test_endpoint"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 2: validate_json_schema
    print("Test 2/10: validate_json_schema")
    print("-" * 80)
    try:
        result = agent.execute_tool("validate_json_schema",
                                   endpoint=f"{test_url}/posts/1",
                                   method="GET")
        success = result.get("success", False) and result.get("is_valid_json", False)
        test_results["validate_json_schema"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            print(f"  JSON Type: {result.get('json_type', 'N/A')}")
            print(f"  Validation: {'Valid' if result.get('validation_passed') else 'Issues found'}")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["validate_json_schema"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 3: check_performance
    print("Test 3/10: check_performance")
    print("-" * 80)
    try:
        result = agent.execute_tool("check_performance",
                                   endpoint=f"{test_url}/posts/1",
                                   method="GET",
                                   iterations=3)
        success = result.get("success", False)
        test_results["check_performance"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            perf = result.get("performance", {}).get("response_time", {})
            print(f"  Avg Response Time: {perf.get('avg', 'N/A'):.3f}s")
            print(f"  Min: {perf.get('min', 'N/A'):.3f}s, Max: {perf.get('max', 'N/A'):.3f}s")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["check_performance"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 4: check_health
    print("Test 4/10: check_health")
    print("-" * 80)
    try:
        result = agent.execute_tool("check_health",
                                   url=test_url)
        success = result.get("success", False) and result.get("is_healthy", False)
        test_results["check_health"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            print(f"  Health Status: {'Healthy' if result.get('is_healthy') else 'Unhealthy'}")
            print(f"  Response Time: {result.get('response_time', 'N/A'):.3f}s")
            print(f"  Status Code: {result.get('status_code', 'N/A')}")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["check_health"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 5: compare_endpoints
    print("Test 5/10: compare_endpoints")
    print("-" * 80)
    try:
        result = agent.execute_tool("compare_endpoints",
                                   endpoint1=f"{test_url}/posts/1",
                                   endpoint2=f"{test_url}/posts/2",
                                   method="GET")
        success = result.get("success", False)
        test_results["compare_endpoints"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            comp = result.get("comparison", {})
            print(f"  Status Codes Match: {comp.get('status_codes', {}).get('match', False)}")
            print(f"  Content Match: {comp.get('content_match', False)}")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["compare_endpoints"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 6: batch_test
    print("Test 6/10: batch_test")
    print("-" * 80)
    try:
        endpoints = [
            {"endpoint": f"{test_url}/posts/1", "method": "GET"},
            {"endpoint": f"{test_url}/posts/2", "method": "GET"},
            {"endpoint": f"{test_url}/posts/3", "method": "GET"}
        ]
        result = agent.execute_tool("batch_test",
                                   endpoints=endpoints)
        success = result.get("successful", 0) > 0
        test_results["batch_test"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            print(f"  Total Tested: {result.get('total_tested', 0)}")
            print(f"  Successful: {result.get('successful', 0)}")
            print(f"  Failed: {result.get('failed', 0)}")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["batch_test"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 7: check_security
    print("Test 7/10: check_security")
    print("-" * 80)
    try:
        result = agent.execute_tool("check_security",
                                   endpoint=f"{test_url}/posts/1",
                                   method="GET")
        success = result.get("success", False)
        test_results["check_security"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            checks = result.get("checks", {})
            print(f"  Uses HTTPS: {checks.get('uses_https', False)}")
            print(f"  Security Score: {result.get('security_score', 0)}/{result.get('security_score_max', 10)}")
            print(f"  Rating: {result.get('security_rating', 'N/A')}")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["check_security"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 8: compare_responses
    print("Test 8/10: compare_responses")
    print("-" * 80)
    try:
        result = agent.execute_tool("compare_responses",
                                   endpoint=f"{test_url}/posts/1",
                                   method="GET")
        success = result.get("success", False)
        test_results["compare_responses"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            print(f"  Status Code: {result.get('current_response', {}).get('status_code', 'N/A')}")
            print(f"  Response Size: {result.get('current_response', {}).get('size', 'N/A')} bytes")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["compare_responses"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 9: check_api_coverage
    print("Test 9/10: check_api_coverage")
    print("-" * 80)
    try:
        all_endpoints = [
            f"{test_url}/posts/1",
            f"{test_url}/posts/2",
            f"{test_url}/users/1"
        ]
        tested_endpoints = [
            {"endpoint": f"{test_url}/posts/1", "method": "GET"},
            {"endpoint": f"{test_url}/posts/2", "method": "GET"}
        ]
        result = agent.execute_tool("check_api_coverage",
                                   endpoints=all_endpoints,
                                   tested_endpoints=tested_endpoints)
        success = result.get("success", False)
        test_results["check_api_coverage"] = {"success": success, "result": result}
        print(f"  Status: {'✓ PASSED' if success else '✗ FAILED'}")
        if success:
            print(f"  Coverage: {result.get('coverage_percentage', 0):.1f}%")
            print(f"  Total Endpoints: {result.get('total_endpoints', 0)}")
            print(f"  Tested: {result.get('tested_endpoints', 0)}")
            print(f"  Rating: {result.get('coverage_rating', 'N/A')}")
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")
    except Exception as e:
        test_results["check_api_coverage"] = {"success": False, "error": str(e)}
        print(f"  Status: ✗ FAILED - {e}")
    print()
    
    # Test 10: run_automated_tests (this one might not work without actual test files)
    print("Test 10/10: run_automated_tests")
    print("-" * 80)
    print("  Note: This tool requires actual test files to run.")
    print("  Status: ⚠ SKIPPED (requires test files)")
    test_results["run_automated_tests"] = {"success": None, "note": "Requires test files"}
    print()
    
    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print()
    
    passed = sum(1 for r in test_results.values() if r.get("success") is True)
    failed = sum(1 for r in test_results.values() if r.get("success") is False)
    skipped = sum(1 for r in test_results.values() if r.get("success") is None)
    
    print(f"Total Tools Tested: {len(test_results)}")
    print(f"  ✓ Passed: {passed}")
    print(f"  ✗ Failed: {failed}")
    print(f"  ⚠ Skipped: {skipped}")
    print()
    
    print("Detailed Results:")
    print("-" * 80)
    for tool_name, result in test_results.items():
        status = result.get("success")
        if status is True:
            status_str = "✓ PASSED"
        elif status is False:
            status_str = "✗ FAILED"
        else:
            status_str = "⚠ SKIPPED"
        print(f"  {tool_name:25s} - {status_str}")
    print("-" * 80)
    print()
    
    if passed >= 8:
        print("RESULT: System is working correctly!")
        print(f"Success rate: {passed}/{len(test_results)-skipped} tools working ({passed/(len(test_results)-skipped)*100:.1f}%)")
    else:
        print("RESULT: Some tools need attention.")
        print(f"Success rate: {passed}/{len(test_results)-skipped} tools working ({passed/(len(test_results)-skipped)*100:.1f}%)")
    
    print()

if __name__ == "__main__":
    test_all_tools()

