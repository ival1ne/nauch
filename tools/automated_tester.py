import json
import subprocess
import sys
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime


class AutomatedTester:
    
    def __init__(self):
        self.test_results = []
    
    def run_pytest(self, test_file: str, additional_args: Optional[List[str]] = None) -> Dict[str, Any]:
        args = [sys.executable, "-m", "pytest", test_file, "-v", "--json-report", "--json-report-file=test_report.json"]
        
        if additional_args:
            args.extend(additional_args)
        
        try:
            result = subprocess.run(
                args,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            report = {}
            report_file = Path("test_report.json")
            if report_file.exists():
                with open(report_file, "r", encoding="utf-8") as f:
                    report = json.load(f)
                report_file.unlink()
            
            test_result = {
                "timestamp": datetime.now().isoformat(),
                "test_file": test_file,
                "return_code": result.returncode,
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "report": report
            }
            
            self.test_results.append(test_result)
            return test_result
            
        except subprocess.TimeoutExpired:
            return {
                "timestamp": datetime.now().isoformat(),
                "test_file": test_file,
                "success": False,
                "error": "Test execution timeout (300s)"
            }
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "test_file": test_file,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
    
    def run_unit_tests(self, test_path: str) -> Dict[str, Any]:
        return self.run_pytest(test_path)
    
    def run_integration_tests(self, test_path: str) -> Dict[str, Any]:
        return self.run_pytest(test_path, ["-m", "integration"])
    
    def validate_code(self, code_path: str, linter: str = "pylint") -> Dict[str, Any]:
        try:
            if linter == "pylint":
                result = subprocess.run(
                    [sys.executable, "-m", "pylint", code_path],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            elif linter == "flake8":
                result = subprocess.run(
                    [sys.executable, "-m", "flake8", code_path],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            else:
                return {
                    "timestamp": datetime.now().isoformat(),
                    "success": False,
                    "error": f"Unsupported linter: {linter}"
                }
            
            return {
                "timestamp": datetime.now().isoformat(),
                "code_path": code_path,
                "linter": linter,
                "return_code": result.returncode,
                "success": result.returncode == 0,
                "output": result.stdout,
                "errors": result.stderr
            }
            
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "code_path": code_path,
                "linter": linter,
                "success": False,
                "error": str(e)
            }
    
    def get_test_summary(self) -> Dict[str, Any]:
        if not self.test_results:
            return {"total": 0, "message": "No tests executed"}
        
        total = len(self.test_results)
        successful = sum(1 for r in self.test_results if r.get("success", False))
        failed = total - successful
        
        return {
            "total_test_suites": total,
            "successful": successful,
            "failed": failed,
            "success_rate": successful / total if total > 0 else 0,
            "timestamp": datetime.now().isoformat()
        }


def run_automated_tests_tool(test_file: str, test_type: str = "unit") -> Dict[str, Any]:
    tester = AutomatedTester()
    
    if test_type == "unit":
        return tester.run_unit_tests(test_file)
    elif test_type == "integration":
        return tester.run_integration_tests(test_file)
    else:
        return tester.run_pytest(test_file)
