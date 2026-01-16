"""
LLM model integration example
This file contains examples of how to integrate agents with various LLM models
"""

from typing import Dict, List, Any, Callable, Optional
import os


def create_model_handler(
    model_type: str = "openai",
    **model_kwargs
) -> Callable:
    """
    Create model handler for use in agents
    
    Args:
        model_type: Model type ("groq", "huggingface", "together", "gguf", "openai", "deepseek", "custom")
        **model_kwargs: Model parameters
        
    Returns:
        Handler function for use in agents
        
    Examples:
        # Groq API (recommended)
        handler = create_model_handler("groq", api_key=os.getenv("GROQ_API_KEY"))
        
        # Local GGUF model
        handler = create_model_handler("gguf", model_path="path/to/model.gguf")
    """
    
    if model_type == "openai":
        def openai_handler(
            system_prompt: str,
            user_message: str,
            history: List[Dict],
            tools: Dict[str, Callable]
        ) -> Dict[str, Any]:
            """Handler for OpenAI API"""
            try:
                import openai
                
                messages = [{"role": "system", "content": system_prompt}]
                messages.extend(history)
                messages.append({"role": "user", "content": user_message})
                
                # Add tool descriptions
                tool_descriptions = "\n".join([
                    f"- {name}: {func.__doc__ or 'No description'}"
                    for name, func in tools.items()
                ])
                messages.append({
                    "role": "system",
                    "content": f"Available tools:\n{tool_descriptions}"
                })
                
                response = openai.ChatCompletion.create(
                    model=model_kwargs.get("model", "gpt-4"),
                    messages=messages,
                    **{k: v for k, v in model_kwargs.items() if k != "model"}
                )
                
                return {
                    "content": response.choices[0].message.content,
                    "usage": response.usage,
                    "model": response.model
                }
            except ImportError:
                return {"error": "OpenAI library not installed"}
            except Exception as e:
                return {"error": str(e)}
        
        return openai_handler
    
    elif model_type == "local" or model_type == "gguf":
        def local_handler(
            system_prompt: str,
            user_message: str,
            history: List[Dict],
            tools: Dict[str, Callable]
        ) -> Dict[str, Any]:
            """Handler for local GGUF model via llama-cpp-python"""
            try:
                from llama_cpp import Llama
                from pathlib import Path
                
                model_path = model_kwargs.get("model_path")
                if not model_path:
                    return {"error": "model_path required for local model"}
                
                # Convert to absolute path
                model_path = Path(model_path)
                if not model_path.is_absolute():
                    # If relative path, make absolute from current directory
                    from pathlib import Path as PathLib
                    base_dir = PathLib(__file__).parent.parent
                    model_path = base_dir / model_path
                
                # Check file existence
                if not model_path.exists():
                    return {
                        "error": f"Model file not found: {model_path}",
                        "absolute_path": str(model_path.absolute())
                    }
                
                # Check if model is already loaded (cache)
                if not hasattr(local_handler, "_model_instance"):
                    print(f"Loading model: {model_path.name}")
                    print(f"Full model path: {model_path.absolute()}")
                    print("Initializing processing (GPU acceleration will be used if available)...")
                    
                    # GPU settings
                    n_gpu_layers = model_kwargs.get("n_gpu_layers", -1)  # -1 = all layers on GPU
                    n_ctx = model_kwargs.get("n_ctx", 4096)  # Context size
                    n_threads = model_kwargs.get("n_threads", None)  # CPU threads
                    
                    try:
                        # Use absolute path as string
                        model_path_str = str(model_path.absolute())
                        
                        print(f"Model loading parameters:")
                        print(f"  GPU layers: {n_gpu_layers}")
                        print(f"  Context size: {n_ctx} tokens")
                        print(f"  CPU threads: {n_threads or 'automatic'}")
                        
                        # MoE models may require additional parameters
                        llama_kwargs = {
                            "model_path": model_path_str,
                            "n_ctx": n_ctx,
                            "n_threads": n_threads,
                            "n_gpu_layers": n_gpu_layers,
                            "verbose": model_kwargs.get("verbose", False),
                            "use_mmap": True,  # Use memory mapping for large models
                            "use_mlock": False  # Don't lock memory
                        }
                        
                        # MoE models may require special configuration
                        # Try loading with basic parameters
                        local_handler._model_instance = Llama(**llama_kwargs)
                        print("Model successfully loaded into memory")
                        if n_gpu_layers > 0:
                            print(f"Using GPU acceleration: {n_gpu_layers} layers processed on GPU")
                        else:
                            print("Using CPU for processing")
                    except Exception as e:
                        import traceback
                        error_details = traceback.format_exc()
                        error_str = str(e)
                        
                        # Check specific errors
                        hints = []
                        if "unknown model architecture" in error_str.lower() or "minimax" in error_str.lower() or "moe" in error_str.lower():
                            hints.append("MiniMax-M2 is a MoE (Mixture of Experts) model")
                            hints.append("Special MoE support required in llama-cpp-python")
                            hints.append("Try:")
                            hints.append("  1. Install latest version: python -m pip install llama-cpp-python --upgrade --no-binary :all: --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu121")
                            hints.append("  2. Or from GitHub: python -m pip install git+https://github.com/abetlen/llama-cpp-python.git")
                            hints.append("  3. Or use API instead of local model (Groq, Hugging Face)")
                            hints.append("  4. Or use another model (Llama, Mistral, Qwen)")
                        elif "memory" in error_str.lower() or "out of memory" in error_str.lower():
                            hints.append("Insufficient memory (model 128GB)")
                            hints.append("Try reducing n_ctx or use CPU")
                        else:
                            hints.append("Check: 1) model file exists, 2) llama-cpp-python installed with GPU support, 3) sufficient memory")
                        
                        return {
                            "error": f"Model loading error: {error_str}",
                            "model_path": model_path_str,
                            "error_type": type(e).__name__,
                            "hints": hints,
                            "traceback": error_details
                        }
                
                model = local_handler._model_instance
                
                # Build prompt
                tool_descriptions = "\n".join([
                    f"- {name}: {func.__doc__ or 'No description'}"
                    for name, func in tools.items()
                ])
                
                # Collect messages into prompt
                prompt_parts = [f"System: {system_prompt}"]
                prompt_parts.append(f"\nAvailable tools:\n{tool_descriptions}")
                
                # Add history
                for msg in history:
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    prompt_parts.append(f"\n{role.capitalize()}: {content}")
                
                prompt_parts.append(f"\nUser: {user_message}")
                prompt_parts.append("\nAssistant:")
                
                full_prompt = "".join(prompt_parts)
                
                # Generate response
                temperature = model_kwargs.get("temperature", 0.7)
                max_tokens = model_kwargs.get("max_tokens", 2000)
                top_p = model_kwargs.get("top_p", 0.9)
                
                response = model(
                    full_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    stop=["User:", "System:"],
                    echo=False
                )
                
                content = response["choices"][0]["text"].strip()
                
                return {
                    "content": content,
                    "model": str(model_path.name),
                    "usage": {
                        "prompt_tokens": response.get("usage", {}).get("prompt_tokens", 0),
                        "completion_tokens": response.get("usage", {}).get("completion_tokens", 0),
                        "total_tokens": response.get("usage", {}).get("total_tokens", 0)
                    }
                }
                
            except ImportError:
                return {
                    "error": "llama-cpp-python not installed",
                    "hint": "Install with: pip install llama-cpp-python",
                    "gpu_hint": "For GPU support: pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu121"
                }
            except Exception as e:
                return {
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        
        return local_handler
    
    elif model_type == "groq":
        def groq_handler(
            system_prompt: str,
            user_message: str,
            history: List[Dict],
            tools: Dict[str, Callable]
        ) -> Dict[str, Any]:
            """Handler for Groq API (free, fast)"""
            try:
                from groq import Groq
                
                api_key = model_kwargs.get("api_key")
                if not api_key:
                    return {"error": "Groq API key required. Get it at https://console.groq.com"}
                
                client = Groq(api_key=api_key)
                
                messages = [{"role": "system", "content": system_prompt}]
                messages.extend(history)
                
                # Add tool descriptions
                tool_descriptions = "\n".join([
                    f"- {name}: {func.__doc__ or 'No description'}"
                    for name, func in tools.items()
                ])
                messages.append({
                    "role": "system",
                    "content": f"Available tools:\n{tool_descriptions}"
                })
                
                messages.append({"role": "user", "content": user_message})
                
                model = model_kwargs.get("model", "llama-3.3-70b-versatile")  # Updated: llama-3.1-70b-versatile is deprecated
                
                response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=model_kwargs.get("temperature", 0.7),
                    max_tokens=model_kwargs.get("max_tokens", 2000)
                )
                
                return {
                    "content": response.choices[0].message.content,
                    "model": model,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    } if response.usage else None
                }
            except ImportError:
                return {"error": "Groq library not installed. Run: pip install groq"}
            except Exception as e:
                return {"error": str(e), "error_type": type(e).__name__}
        
        return groq_handler
    
    elif model_type == "huggingface":
        def huggingface_handler(
            system_prompt: str,
            user_message: str,
            history: List[Dict],
            tools: Dict[str, Callable]
        ) -> Dict[str, Any]:
            """Handler for Hugging Face Inference API (free tier)"""
            try:
                import requests
                
                api_key = model_kwargs.get("api_key")
                model = model_kwargs.get("model", "mistralai/Mistral-7B-Instruct-v0.2")
                api_url = f"https://api-inference.huggingface.co/models/{model}"
                
                headers = {}
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                
                # Build prompt
                tool_descriptions = "\n".join([
                    f"- {name}: {func.__doc__ or 'No description'}"
                    for name, func in tools.items()
                ])
                
                prompt = f"{system_prompt}\n\nAvailable tools:\n{tool_descriptions}\n\n"
                for msg in history:
                    prompt += f"{msg['role']}: {msg['content']}\n"
                prompt += f"user: {user_message}\nassistant:"
                
                payload = {
                    "inputs": prompt,
                    "parameters": {
                        "temperature": model_kwargs.get("temperature", 0.7),
                        "max_new_tokens": model_kwargs.get("max_tokens", 500),
                        "return_full_text": False
                    }
                }
                
                response = requests.post(api_url, headers=headers, json=payload, timeout=30)
                response.raise_for_status()
                
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    content = result[0].get("generated_text", "")
                else:
                    content = str(result)
                
                return {
                    "content": content.strip(),
                    "model": model
                }
            except ImportError:
                return {"error": "requests library required"}
            except Exception as e:
                return {"error": str(e), "error_type": type(e).__name__}
        
        return huggingface_handler
    
    elif model_type == "together":
        def together_handler(
            system_prompt: str,
            user_message: str,
            history: List[Dict],
            tools: Dict[str, Callable]
        ) -> Dict[str, Any]:
            """Handler for Together.ai API (free credits)"""
            try:
                import requests
                
                api_key = model_kwargs.get("api_key")
                if not api_key:
                    return {"error": "Together.ai API key required. Get it at https://api.together.xyz"}
                
                model = model_kwargs.get("model", "mistralai/Mixtral-8x7B-Instruct-v0.1")
                api_url = "https://api.together.xyz/inference"
                
                messages = [{"role": "system", "content": system_prompt}]
                messages.extend(history)
                
                # Add tool descriptions
                tool_descriptions = "\n".join([
                    f"- {name}: {func.__doc__ or 'No description'}"
                    for name, func in tools.items()
                ])
                messages.append({
                    "role": "system",
                    "content": f"Available tools:\n{tool_descriptions}"
                })
                messages.append({"role": "user", "content": user_message})
                
                payload = {
                    "model": model,
                    "messages": messages,
                    "temperature": model_kwargs.get("temperature", 0.7),
                    "max_tokens": model_kwargs.get("max_tokens", 2000)
                }
                
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                
                response = requests.post(api_url, headers=headers, json=payload, timeout=60)
                response.raise_for_status()
                
                result = response.json()
                
                return {
                    "content": result["output"]["choices"][0]["message"]["content"],
                    "model": model,
                    "usage": result.get("output", {}).get("usage")
                }
            except ImportError:
                return {"error": "requests library required"}
            except Exception as e:
                return {"error": str(e), "error_type": type(e).__name__}
        
        return together_handler
    
    elif model_type == "deepseek":
        def deepseek_handler(
            system_prompt: str,
            user_message: str,
            history: List[Dict],
            tools: Dict[str, Callable]
        ) -> Dict[str, Any]:
            """Handler for DeepSeek API (OpenAI-compatible)"""
            try:
                from openai import OpenAI
                
                api_key = model_kwargs.get("api_key")
                base_url = model_kwargs.get("base_url", "https://api.artemox.com/v1")
                
                if not api_key:
                    return {"error": "DeepSeek API key required"}
                
                # Create OpenAI client (compatible with DeepSeek API)
                # Add default headers to avoid Cloudflare blocking
                default_headers = {
                    "User-Agent": "Python-OpenAI-Client/1.0",
                    "Accept": "application/json"
                }
                
                client = OpenAI(
                    api_key=api_key,
                    base_url=base_url,
                    default_headers=default_headers
                )
                
                messages = [{"role": "system", "content": system_prompt}]
                messages.extend(history)
                
                # Add tool descriptions
                tool_descriptions = "\n".join([
                    f"- {name}: {func.__doc__ or 'No description'}"
                    for name, func in tools.items()
                ])
                messages.append({
                    "role": "system",
                    "content": f"Available tools:\n{tool_descriptions}\n\nIMPORTANT: When user requests to test or check something, you MUST return a JSON object with 'action' field to execute the tool automatically. Example: {{\"action\": \"test_endpoint\", \"endpoint\": \"https://api.example.com/users\", \"method\": \"GET\"}}"
                })
                
                messages.append({"role": "user", "content": user_message})
                
                # Use advanced DeepSeek model
                # deepseek-chat - main model
                # deepseek-coder - for programming
                # deepseek-chat-32k - with large context
                model = model_kwargs.get("model", "deepseek-chat")
                
                # Request parameters
                request_params = {
                    "model": model,
                    "messages": messages,
                    "temperature": model_kwargs.get("temperature", 0.7),
                    "max_tokens": model_kwargs.get("max_tokens", 2000),
                }
                
                # Optional parameters
                if model_kwargs.get("top_p"):
                    request_params["top_p"] = model_kwargs.get("top_p")
                if model_kwargs.get("stream"):
                    request_params["stream"] = model_kwargs.get("stream")
                if model_kwargs.get("timeout"):
                    request_params["timeout"] = model_kwargs.get("timeout")
                
                # Send request
                response = client.chat.completions.create(**request_params)
                
                return {
                    "content": response.choices[0].message.content,
                    "model": model,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                        "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                        "total_tokens": response.usage.total_tokens if response.usage else 0
                    } if response.usage else None
                }
            except ImportError:
                return {"error": "OpenAI library not installed. Run: pip install openai"}
            except Exception as e:
                return {"error": str(e), "error_type": type(e).__name__}
        
        return deepseek_handler
    
    elif model_type == "custom":
        # Custom handler
        custom_handler_func = model_kwargs.get("handler_func")
        if custom_handler_func:
            return custom_handler_func
        else:
            raise ValueError("For 'custom' type, handler_func parameter is required")
    
    else:
        raise ValueError(f"Unknown model type: {model_type}")


def simple_chat_handler(
    system_prompt: str,
    user_message: str,
    history: List[Dict],
    tools: Dict[str, Callable]
) -> Dict[str, Any]:
    """
    Simple handler for demonstration (without real model)
    
    Used when model is not yet loaded
    """
    # Analyze user request for tool commands
    tool_suggestions = []
    
    # Simple request analysis
    user_lower = user_message.lower()
    
    if any(word in user_lower for word in ["test", "endpoint", "api"]):
        if "test_endpoint" in tools:
            tool_suggestions.append("test_endpoint")
    
    if any(word in user_lower for word in ["test", "pytest", "automated"]):
        if "run_automated_tests" in tools:
            tool_suggestions.append("run_automated_tests")
    
    if any(word in user_lower for word in ["health", "monitoring", "monitor"]):
        if "check_health" in tools:
            tool_suggestions.append("check_health")
    
    response_content = f"""I received your request: "{user_message}"

System prompt: {system_prompt[:100]}...

Available tools: {', '.join(tools.keys())}

"""
    
    if tool_suggestions:
        response_content += f"Recommended tools for your request: {', '.join(tool_suggestions)}\n"
    
    response_content += "\nNote: This is a demonstration response. After model loading, a full LLM will be used."
    
    return {
        "content": response_content,
        "suggested_tools": tool_suggestions,
        "type": "demo"
    }

