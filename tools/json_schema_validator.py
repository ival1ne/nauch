import json
import requests
from typing import Dict, Any, Optional, List
from datetime import datetime


class JSONSchemaValidator:
    
    def validate_schema(
        self,
        endpoint: str,
        method: str = "GET",
        expected_schema: Optional[Dict] = None,
        base_url: str = "",
        **kwargs
    ) -> Dict[str, Any]:
        try:
            if base_url and not endpoint.startswith("http"):
                full_url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
            else:
                full_url = endpoint
            
            method_func = getattr(requests, method.lower(), requests.get)
            response = method_func(full_url, **kwargs)
            
            try:
                response_json = response.json()
            except json.JSONDecodeError:
                return {
                    "timestamp": datetime.now().isoformat(),
                    "endpoint": full_url,
                    "method": method,
                    "status_code": response.status_code,
                    "success": False,
                    "error": "Response is not valid JSON",
                    "response_preview": response.text[:200]
                }
            
            validation_result = {
                "timestamp": datetime.now().isoformat(),
                "endpoint": full_url,
                "method": method,
                "status_code": response.status_code,
                "is_valid_json": True,
                "json_type": type(response_json).__name__,
                "validation_passed": True,
                "issues": []
            }
            
            if expected_schema:
                schema_issues = self._validate_against_schema(response_json, expected_schema)
                validation_result["issues"] = schema_issues
                validation_result["validation_passed"] = len(schema_issues) == 0
                validation_result["expected_schema"] = expected_schema
            
            structure_analysis = self._analyze_structure(response_json)
            validation_result["structure"] = structure_analysis
            
            type_issues = self._check_data_types(response_json)
            if type_issues:
                validation_result["issues"].extend(type_issues)
                validation_result["validation_passed"] = False
            
            validation_result["success"] = True
            return validation_result
            
        except requests.exceptions.RequestException as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "endpoint": endpoint,
                "method": method,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "endpoint": endpoint,
                "method": method,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
    
    def _validate_against_schema(self, data: Any, schema: Dict) -> List[str]:
        issues = []
        
        if isinstance(schema, dict):
            if isinstance(data, dict):
                required_fields = schema.get("required", [])
                for field in required_fields:
                    if field not in data:
                        issues.append(f"Missing required field: {field}")
                
                properties = schema.get("properties", {})
                for field, field_schema in properties.items():
                    if field in data:
                        field_type = field_schema.get("type")
                        if field_type:
                            if not self._check_type(data[field], field_type):
                                issues.append(f"Field '{field}' has wrong type. Expected {field_type}, got {type(data[field]).__name__}")
            
            root_type = schema.get("type")
            if root_type and not self._check_type(data, root_type):
                issues.append(f"Root element has wrong type. Expected {root_type}, got {type(data).__name__}")
        
        return issues
    
    def _check_type(self, value: Any, expected_type: str) -> bool:
        type_mapping = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict,
            "null": type(None)
        }
        
        expected_python_type = type_mapping.get(expected_type)
        if expected_python_type:
            if isinstance(expected_python_type, tuple):
                return isinstance(value, expected_python_type)
            return isinstance(value, expected_python_type)
        return True
    
    def _analyze_structure(self, data: Any, path: str = "") -> Dict[str, Any]:
        if isinstance(data, dict):
            return {
                "type": "object",
                "keys": list(data.keys()),
                "key_count": len(data),
                "nested_objects": {
                    k: self._analyze_structure(v, f"{path}.{k}" if path else k)
                    for k, v in data.items() if isinstance(v, (dict, list))
                }
            }
        elif isinstance(data, list):
            if len(data) > 0:
                first_item_analysis = self._analyze_structure(data[0], f"{path}[0]")
                return {
                    "type": "array",
                    "length": len(data),
                    "item_structure": first_item_analysis
                }
            return {
                "type": "array",
                "length": 0
            }
        else:
            return {
                "type": type(data).__name__,
                "value_preview": str(data)[:50] if not isinstance(data, (dict, list)) else None
            }
    
    def _check_data_types(self, data: Any) -> List[str]:
        issues = []
        
        if isinstance(data, dict):
            for key, value in data.items():
                if value is None:
                    issues.append(f"Field '{key}' is None (может быть проблемой)")
                nested_issues = self._check_data_types(value)
                issues.extend([f"{key}.{issue}" for issue in nested_issues])
        elif isinstance(data, list):
            for i, item in enumerate(data):
                nested_issues = self._check_data_types(item)
                issues.extend([f"[{i}].{issue}" for issue in nested_issues])
        
        return issues


_validator = JSONSchemaValidator()


def validate_json_schema_tool(
    endpoint: str,
    method: str = "GET",
    expected_schema: Optional[Dict] = None,
    base_url: str = "",
    **kwargs
) -> Dict[str, Any]:
    return _validator.validate_schema(
        endpoint=endpoint,
        method=method,
        expected_schema=expected_schema,
        base_url=base_url,
        **kwargs
    )
