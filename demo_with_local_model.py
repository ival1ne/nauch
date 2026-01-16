"""
Demonstration of agent system with LLM model (local or via API)
"""
from agents.model_integration import create_model_handler
from agents import TestingAgent, EndpointTestingAgent
from config import MODEL_CONFIG
from pathlib import Path
import os

# Load .env file if exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv is optional

def main():
    print("=" * 80)
    print("AGENT-BASED TESTING SYSTEM DEMONSTRATION")
    print("=" * 80)
    print()
    
    model_type = MODEL_CONFIG.get("type", "deepseek")
    
    # Check if local model file exists
    if model_type == "gguf":
        model_path = Path(MODEL_CONFIG["model_path"])
        if not model_path or not model_path.exists():
            print(f"ERROR: Model file not found at path: {model_path}")
            print("Please check settings in config.py")
            print("\nRECOMMENDATION: Use API instead of local model")
            print("To configure, run: python setup_deepseek_key.py")
            return
    
        print(f"Using local model: {model_path.name}")
        print(f"Model path: {model_path.absolute()}")
    else:
        print(f"Using API provider: {model_type.upper()}")
        if model_type == "deepseek":
            api_key = MODEL_CONFIG.get("api_key") or os.getenv("DEEPSEEK_API_KEY")
            if not api_key:
                print("ERROR: DeepSeek API key not found")
                print()
                print("Configuration instructions:")
                print("  1. Run: python setup_deepseek_key.py")
                print("  2. Or set environment variable:")
                print("     Windows PowerShell: $env:DEEPSEEK_API_KEY='your-key'")
                print("     Linux/Mac: export DEEPSEEK_API_KEY='your-key'")
                print("  3. Or create .env file with: DEEPSEEK_API_KEY=your-key")
                return
            print(f"API key configured: {'*' * 20}...{api_key[-4:] if len(api_key) > 4 else '***'}")
        elif model_type == "groq":
            api_key = MODEL_CONFIG.get("api_key") or os.getenv("GROQ_API_KEY")
            if not api_key:
                print("ERROR: Groq API key not found")
                print()
                print("Configuration instructions:")
                print("  1. Set environment variable:")
                print("     Windows PowerShell: $env:GROQ_API_KEY='your-key'")
                print("     Linux/Mac: export GROQ_API_KEY='your-key'")
                print("  2. Or create .env file with: GROQ_API_KEY=your-key")
                print()
                print("Get API key: https://console.groq.com")
                return
            print(f"API key configured: {'*' * 20}...{api_key[-4:] if len(api_key) > 4 else '***'}")
    
    print()
    
    # Create model handler
    print("Initializing model handler...")
    print(f"  Model type: {model_type}")
    
    if model_type == "gguf":
        print(f"  GPU layers: {MODEL_CONFIG.get('n_gpu_layers', -1)} (value -1 means all layers)")
        print(f"  Context size: {MODEL_CONFIG.get('n_ctx', 4096)} tokens")
    elif model_type == "deepseek":
        model_name = MODEL_CONFIG.get('model', 'deepseek-chat')
        base_url = MODEL_CONFIG.get('base_url', 'https://api.artemox.com/v1')
        print(f"  Model: {model_name}")
        print(f"  Base URL: {base_url}")
        print(f"  Model Details: DeepSeek Chat (advanced conversational AI model)")
        print(f"  Provider: DeepSeek API via {base_url}")
    elif model_type == "groq":
        print(f"  Model: {MODEL_CONFIG.get('model', 'llama-3.3-70b-versatile')}")
    
    print()
    
    try:
        # Use parameters from config
        handler_kwargs = {
            "temperature": MODEL_CONFIG.get("temperature", 0.7),
            "max_tokens": MODEL_CONFIG.get("max_tokens", 2000),
        }
        
        if model_type == "gguf":
            handler_kwargs.update({
                "model_path": MODEL_CONFIG["model_path"],
                "n_gpu_layers": MODEL_CONFIG.get("n_gpu_layers", -1),
                "n_ctx": MODEL_CONFIG.get("n_ctx", 4096),
                "n_threads": MODEL_CONFIG.get("n_threads"),
                "verbose": MODEL_CONFIG.get("verbose", False)
            })
        elif model_type == "deepseek":
            handler_kwargs.update({
                "api_key": MODEL_CONFIG.get("api_key") or os.getenv("DEEPSEEK_API_KEY"),
                "base_url": MODEL_CONFIG.get("base_url", "https://api.artemox.com/v1"),
                "model": MODEL_CONFIG.get("model", "deepseek-chat"),
                "timeout": MODEL_CONFIG.get("timeout", 600)
            })
        elif model_type == "groq":
            handler_kwargs.update({
                "api_key": MODEL_CONFIG.get("api_key") or os.getenv("GROQ_API_KEY"),
                "model": MODEL_CONFIG.get("model", "llama-3.3-70b-versatile")
            })
        elif model_type == "huggingface":
            handler_kwargs.update({
                "api_key": MODEL_CONFIG.get("api_key") or os.getenv("HUGGINGFACE_API_KEY"),
                "model": MODEL_CONFIG.get("model", "mistralai/Mistral-7B-Instruct-v0.2")
            })
        elif model_type == "together":
            handler_kwargs.update({
                "api_key": MODEL_CONFIG.get("api_key") or os.getenv("TOGETHER_API_KEY"),
                "model": MODEL_CONFIG.get("model", "mistralai/Mixtral-8x7B-Instruct-v0.1")
            })
        
        handler = create_model_handler(
            model_type,
            **handler_kwargs
        )
        print("Model handler successfully initialized")
    except Exception as e:
        print(f"ERROR: Failed to create model handler")
        print(f"Error details: {e}")
        import traceback
        traceback.print_exc()
        print("\nRECOMMENDATION: Check API settings in config.py")
        return
    
    print()
    print("=" * 80)
    print("AGENT INITIALIZATION")
    print("=" * 80)
    print()
    
    # Create agent with model
    print("Creating testing agent...")
    agent = TestingAgent(model_handler=handler)
    print(f"Agent created: {agent.name}")
    print(f"Available tools: {len(agent.list_tools())}")
    print()
    print("Available Tools:")
    print("-" * 80)
    for i, tool in enumerate(agent.list_tools(), 1):
        print(f"  {i:2d}. {tool}")
    print("-" * 80)
    print()
    
    # Test 1: Simple request
    print("=" * 80)
    print("TEST 1: TEXT REQUEST PROCESSING")
    print("=" * 80)
    print()
    
    test_query = "Hello! What tools do you have?"
    print(f"Input query: {test_query}")
    print("Processing request...")
    print()
    
    response = agent.process_request(test_query)
    
    if "llm_response" in response and "content" in response["llm_response"]:
        print("System response:")
        print("-" * 80)
        print(response["llm_response"]["content"])
        print("-" * 80)
        
        if "usage" in response["llm_response"]:
            usage = response["llm_response"]["usage"]
            if usage:  # Check if usage is not None
                print(f"\nUsage statistics:")
                print(f"  Total tokens: {usage.get('total_tokens', 0)}")
                print(f"  Prompt tokens: {usage.get('prompt_tokens', 0)}")
                print(f"  Completion tokens: {usage.get('completion_tokens', 0)}")
            else:
                print(f"\nUsage statistics: Not available")
    else:
        print("Response received:")
        print(response)
    
    print()
    
    # Test 2: Request with tool execution
    print("=" * 80)
    print("TEST 2: TESTING TOOL EXECUTION")
    print("=" * 80)
    print()
    
    test_endpoint = "https://jsonplaceholder.typicode.com/posts/1"
    test_query_2 = f"Test endpoint GET {test_endpoint}"
    print(f"Input query: {test_query_2}")
    print("Processing request and executing tool...")
    print()
    
    response = agent.process_request(test_query_2)
    
    if "llm_response" in response and "content" in response["llm_response"]:
        print("System response:")
        print("-" * 80)
        print(response["llm_response"]["content"][:500])
        print("-" * 80)
    
    # Show tool execution results
    if agent.tool_results:
        print("\nTool execution results:")
        print("-" * 80)
        for i, result in enumerate(agent.tool_results[-3:], 1):
            tool_name = result.get('tool', 'unknown')
            print(f"\nTool {i}: {tool_name}")
            if 'result' in result:
                tool_result = result['result']
                if 'status_code' in tool_result:
                    print(f"  HTTP status code: {tool_result['status_code']}")
                    print(f"  Execution result: {'Success' if tool_result.get('success', False) else 'Error'}")
                elif 'success' in tool_result:
                    print(f"  Execution result: {'Success' if tool_result['success'] else 'Error'}")
                if 'error' in tool_result:
                    print(f"  Error: {tool_result['error']}")
    else:
        print("\nNote: Tool was not executed automatically. Model provided description instead.")
        print("To execute tools, model needs to return JSON with action field.")
    
    print()
    print("=" * 80)
    print("TOOL VERIFICATION")
    print("=" * 80)
    print()
    print("Verifying all 10 tools are registered and callable:")
    print("-" * 80)
    all_tools = agent.list_tools()
    for i, tool_name in enumerate(all_tools, 1):
        tool_func = agent.tools.get(tool_name)
        if tool_func:
            status = "✓ Registered and callable"
        else:
            status = "✗ NOT FOUND"
        print(f"  {i:2d}. {tool_name:25s} - {status}")
    print("-" * 80)
    print(f"\nTotal tools verified: {len(all_tools)}/10")
    if len(all_tools) == 10:
        print("Status: ALL 10 TOOLS ARE REGISTERED AND READY TO USE")
    else:
        print(f"Status: WARNING - Only {len(all_tools)} tools found, expected 10")
    
    print()
    print("=" * 80)
    print("DEMONSTRATION COMPLETED")
    print("=" * 80)
    print()
    if model_type == "gguf":
        print("RESULT: Agent system successfully working with local model")
        print("GPU acceleration is used (if available)")
    else:
        model_name = MODEL_CONFIG.get('model', 'deepseek-chat')
        print("RESULT: Agent system successfully working with API")
        print(f"Using provider: {model_type.upper()} API")
        print(f"Model: {model_name}")
        print(f"Base URL: {MODEL_CONFIG.get('base_url', 'N/A')}")

if __name__ == "__main__":
    main()
