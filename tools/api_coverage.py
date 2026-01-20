from typing import Dict, Any, List, Set
from datetime import datetime


class APICoverageChecker:
    
    def check_coverage(
        self,
        endpoints: List[str],
        tested_endpoints: List[Dict[str, Any]],
        base_url: str = ""
    ) -> Dict[str, Any]:
        try:
            all_endpoints = set()
            for ep in endpoints:
                if base_url and not ep.startswith("http"):
                    normalized = f"{base_url.rstrip('/')}/{ep.lstrip('/')}"
                else:
                    normalized = ep
                all_endpoints.add(normalized)
            
            tested_set = set()
            for test in tested_endpoints:
                ep = test.get("endpoint", "")
                if base_url and not ep.startswith("http"):
                    normalized = f"{base_url.rstrip('/')}/{ep.lstrip('/')}"
                else:
                    normalized = ep
                tested_set.add(normalized)
            
            covered = all_endpoints.intersection(tested_set)
            uncovered = all_endpoints - tested_set
            
            coverage_percentage = (len(covered) / len(all_endpoints) * 100) if all_endpoints else 0
            
            methods_used = {}
            for test in tested_endpoints:
                method = test.get("method", "GET").upper()
                if method not in methods_used:
                    methods_used[method] = 0
                methods_used[method] += 1
            
            result = {
                "timestamp": datetime.now().isoformat(),
                "total_endpoints": len(all_endpoints),
                "tested_endpoints": len(tested_set),
                "covered_endpoints": len(covered),
                "uncovered_endpoints": len(uncovered),
                "coverage_percentage": round(coverage_percentage, 2),
                "coverage_rating": (
                    "excellent" if coverage_percentage >= 90 else
                    "good" if coverage_percentage >= 70 else
                    "fair" if coverage_percentage >= 50 else
                    "poor"
                ),
                "methods_used": methods_used,
                "covered": list(covered),
                "uncovered": list(uncovered),
                "success": True
            }
            
            return result
            
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }


def check_api_coverage_tool(
    endpoints: List[str],
    tested_endpoints: List[Dict[str, Any]],
    base_url: str = ""
) -> Dict[str, Any]:
    checker = APICoverageChecker()
    return checker.check_coverage(endpoints, tested_endpoints, base_url)
