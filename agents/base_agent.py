"""
Base class for agents
"""
from typing import Dict, List, Any, Optional, Callable
from abc import ABC, abstractmethod
import json


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(
        self,
        name: str,
        system_prompt: str,
        tools: Optional[Dict[str, Callable]] = None
    ):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools or {}
        self.conversation_history = []
        self.tool_results = []
    
    def add_tool(self, name: str, tool_func: Callable):
        """Add tool to agent"""
        self.tools[name] = tool_func
    
    def remove_tool(self, name: str):
        """Remove tool from agent"""
        if name in self.tools:
            del self.tools[name]
    
    def list_tools(self) -> List[str]:
        """Get list of available tools"""
        return list(self.tools.keys())
    
    def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """
        Execute tool
        
        Args:
            tool_name: Tool name
            **kwargs: Tool parameters
            
        Returns:
            Tool execution result
        """
        if tool_name not in self.tools:
            return {
                "error": f"Tool '{tool_name}' not found",
                "available_tools": self.list_tools()
            }
        
        try:
            result = self.tools[tool_name](**kwargs)
            self.tool_results.append({
                "tool": tool_name,
                "parameters": kwargs,
                "result": result
            })
            return result
        except Exception as e:
            error_result = {
                "error": str(e),
                "error_type": type(e).__name__,
                "tool": tool_name,
                "parameters": kwargs
            }
            self.tool_results.append(error_result)
            return error_result
    
    def add_to_history(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    @abstractmethod
    def process_request(self, user_request: str, **kwargs) -> Dict[str, Any]:
        """
        Process user request
        
        Args:
            user_request: User request
            **kwargs: Additional parameters
            
        Returns:
            Processing result
        """
        pass
    
    def get_summary(self) -> Dict[str, Any]:
        """Get agent work summary"""
        return {
            "name": self.name,
            "tools_count": len(self.tools),
            "tools": self.list_tools(),
            "conversation_messages": len(self.conversation_history),
            "tool_executions": len(self.tool_results)
        }


class SimpleAgent(BaseAgent):
    """Simple agent implementation (for demonstration)"""
    
    def __init__(
        self,
        name: str,
        system_prompt: str,
        tools: Optional[Dict[str, Callable]] = None,
        model_handler: Optional[Callable] = None
    ):
        super().__init__(name, system_prompt, tools)
        self.model_handler = model_handler  # Will be used when model is loaded
    
    def process_request(self, user_request: str, **kwargs) -> Dict[str, Any]:
        """
        Process user request
        
        In this version, it saves the request and returns information.
        When model is loaded, LLM integration will be here.
        """
        self.add_to_history("user", user_request)
        
        # While model is not loaded, return structured response
        response = {
            "agent": self.name,
            "status": "ready",
            "message": "Agent is ready. Waiting for model loading for full functionality.",
            "system_prompt": self.system_prompt[:200] + "..." if len(self.system_prompt) > 200 else self.system_prompt,
            "available_tools": self.list_tools(),
            "user_request": user_request
        }
        
        # If model_handler exists, use it
        if self.model_handler:
            try:
                llm_response = self.model_handler(
                    system_prompt=self.system_prompt,
                    user_message=user_request,
                    history=self.conversation_history,
                    tools=self.tools
                )
                response["llm_response"] = llm_response
                
                # Try to extract and execute tools from model response
                if "content" in llm_response:
                    content = llm_response["content"]
                    
                    # Try to find JSON in response
                    import re
                    json_found = False
                    
                    # First, try to find JSON code blocks (most common format)
                    json_code_block = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.DOTALL)
                    if json_code_block:
                        try:
                            action_json = json.loads(json_code_block.group(1))
                            if "action" in action_json:
                                # Found valid JSON with action, process it
                                json_match_content = json_code_block.group(1)
                                json_found = True
                        except:
                            pass
                    
                    # If not found in code block, search for JSON objects in response
                    if not json_found:
                        # Improved pattern to handle nested objects better
                        json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
                        json_matches = list(re.finditer(json_pattern, content, re.DOTALL))
                        
                        # Try to find the largest/most complete JSON object
                        for json_match in json_matches:
                            try:
                                test_json = json.loads(json_match.group())
                                if "action" in test_json:
                                    json_match_content = json_match.group()
                                    json_found = True
                                    break
                            except:
                                continue
                    
                    # Process found JSON
                    if json_found:
                        json_matches = [json_match_content] if json_found else []
                    else:
                        json_matches = []
                    
                    for json_match_str in json_matches:
                        try:
                            if isinstance(json_match_str, str):
                                action_json = json.loads(json_match_str)
                            else:
                                action_json = json.loads(json_match_str.group())
                            
                            # Determine tool name from various fields
                            action = action_json.get("action", "")
                            tool_name = None
                            
                            # Action to tool mapping - improved to handle all 10 tools
                            action_lower = action.lower()
                            tool_name = None
                            
                            # Direct tool name match
                            if action_lower in self.tools:
                                tool_name = action_lower
                            # Pattern matching for all tools
                            elif "test_endpoint" in action_lower or ("endpoint" in action_lower and "test" in action_lower and "compare" not in action_lower and "batch" not in action_lower):
                                tool_name = "test_endpoint"
                            elif "validate" in action_lower or ("schema" in action_lower and "json" in action_lower):
                                tool_name = "validate_json_schema"
                            elif "performance" in action_lower or ("speed" in action_lower or "time" in action_lower) and "compare" not in action_lower:
                                tool_name = "check_performance"
                            elif "test" in action_lower and "automated" in action_lower:
                                tool_name = "run_automated_tests"
                            elif "health" in action_lower or "monitor" in action_lower:
                                tool_name = "check_health"
                            elif "compare" in action_lower and "endpoint" in action_lower:
                                tool_name = "compare_endpoints"
                            elif "batch" in action_lower or "multiple" in action_lower:
                                tool_name = "batch_test"
                            elif "security" in action_lower or "secure" in action_lower:
                                tool_name = "check_security"
                            elif "compare" in action_lower and "response" in action_lower:
                                tool_name = "compare_responses"
                            elif "coverage" in action_lower or "coverage" in action_lower:
                                tool_name = "check_api_coverage"
                            else:
                                # Try to find directly in JSON
                                tool_name = action_json.get("tool") or action_json.get("tool_name")
                                if tool_name and tool_name not in self.tools:
                                    tool_name = None
                            
                            # If tool found, execute it
                            if tool_name and tool_name in self.tools:
                                # Extract parameters - support all 10 tools
                                tool_params = {}
                                # Common parameters
                                if "endpoint" in action_json:
                                    tool_params["endpoint"] = action_json["endpoint"]
                                if "endpoint1" in action_json:
                                    tool_params["endpoint1"] = action_json["endpoint1"]
                                if "endpoint2" in action_json:
                                    tool_params["endpoint2"] = action_json["endpoint2"]
                                if "endpoints" in action_json:
                                    tool_params["endpoints"] = action_json["endpoints"]
                                if "method" in action_json:
                                    tool_params["method"] = action_json["method"]
                                if "base_url" in action_json:
                                    tool_params["base_url"] = action_json["base_url"]
                                if "expected_schema" in action_json:
                                    tool_params["expected_schema"] = action_json["expected_schema"]
                                if "iterations" in action_json:
                                    tool_params["iterations"] = action_json["iterations"]
                                if "timeout" in action_json:
                                    tool_params["timeout"] = action_json["timeout"]
                                if "compare_with" in action_json:
                                    tool_params["compare_with"] = action_json["compare_with"]
                                if "tested_endpoints" in action_json:
                                    tool_params["tested_endpoints"] = action_json["tested_endpoints"]
                                # Copy all other parameters
                                for key, value in action_json.items():
                                    if key not in ["action", "tool", "tool_name", "agent", "status"]:
                                        if key not in tool_params:
                                            tool_params[key] = value
                                
                                # Execute tool
                                tool_result = self.execute_tool(tool_name, **tool_params)
                                response["tool_execution"] = {
                                    "tool": tool_name,
                                    "parameters": tool_params,
                                    "result": tool_result
                                }
                                
                                # Add result to history for next request
                                self.add_to_history("system", f"Tool {tool_name} executed. Result: {str(tool_result)[:200]}")
                                break  # Executed one tool, enough
                        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                            continue  # Try next JSON
                
            except Exception as e:
                response["error"] = str(e)
        
        self.add_to_history("assistant", str(response))
        return response
    
    def plan_and_execute(self, task: str) -> Dict[str, Any]:
        """
        Plan and execute task
        
        Allows agent to independently plan tool usage
        """
        self.add_to_history("user", f"Task: {task}")
        
        # Planning logic can be added here
        # For now, just return task information
        return {
            "task": task,
            "agent": self.name,
            "status": "planned",
            "message": "Task planned. Ready for execution after model loading."
        }
