"""
Configuration file for agent system
"""
from pathlib import Path

# Directory paths
from pathlib import Path
import os

BASE_DIR = Path(__file__).parent
AGENTS_DIR = BASE_DIR / "agents"
TOOLS_DIR = BASE_DIR / "tools"
PROMPTS_DIR = BASE_DIR / "prompts"
DATA_DIR = BASE_DIR / "data"

# Automatically determine absolute path to model (if local model is used)
MODEL_PATH = BASE_DIR / "results" / "model.gguf"  # Path to local model (if used)

# DeepSeek API - advanced model for agent system
# Get your API key from: https://platform.deepseek.com/
# Available DeepSeek models:
# - deepseek-chat (main, recommended)
# - deepseek-coder (for programming)
# - deepseek-chat-32k (with large context)

# Load API key from .env file if exists
def load_env_file():
    """Load variables from .env file"""
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        try:
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        os.environ[key.strip()] = value.strip()
        except Exception:
            pass  # Ignore .env reading errors

load_env_file()

MODEL_CONFIG = {
    # Model type: "deepseek", "groq", "gguf", "huggingface", "together", "openai", "custom"
    # For other providers, set corresponding environment variables:
    # - Groq: GROQ_API_KEY
    # - Hugging Face: HUGGINGFACE_API_KEY
    # - Together.ai: TOGETHER_API_KEY
    # - OpenAI: OPENAI_API_KEY
    "type": "deepseek",
    
    # Path to GGUF model file (only for "gguf" type)
    "model_path": str(MODEL_PATH.absolute()) if MODEL_PATH.exists() else None,
    
    # Model name (varies by provider)
    # DeepSeek: "deepseek-chat", "deepseek-coder", "deepseek-chat-32k"
    # Groq: "llama-3.3-70b-versatile"
    # Hugging Face: "mistralai/Mistral-7B-Instruct-v0.2"
    # Together: "mistralai/Mixtral-8x7B-Instruct-v0.1"
    "model": "deepseek-chat",
    
    # Base URL for DeepSeek API
    # Official DeepSeek API: https://api.deepseek.com/v1
    # Alternative proxy: https://api.artemox.com/v1 (may have Cloudflare protection)
    "base_url": "https://api.deepseek.com/v1",
    
    # API key - automatically loaded from DEEPSEEK_API_KEY environment variable or .env file
    # Set it using: python setup_deepseek_key.py
    # Or manually: export DEEPSEEK_API_KEY="your-key"
    "api_key": None,
    "temperature": 0.7,
    "max_tokens": 2000,
    "top_p": 0.9,
    "timeout": 600,  # Request timeout (seconds)
    "n_gpu_layers": -1,  # -1 = all layers on GPU, 0 = CPU only, >0 = number of layers on GPU (for local model)
    "n_ctx": 4096,  # Context size (for local model)
    "n_threads": None,  # None = automatically, or number of CPU threads (for local model)
    "verbose": False
}

# Load API key from environment variable or .env file
MODEL_CONFIG["api_key"] = os.getenv("DEEPSEEK_API_KEY")

# Testing settings
TESTING_CONFIG = {
    "default_timeout": 10,
    "default_base_url": "",
    "pytest_timeout": 300,
    "enable_json_reports": True
}

# Monitoring settings
MONITORING_CONFIG = {
    "default_interval": 60,  # seconds
    "default_timeout": 5,
    "enable_logging": True
}

# Logging
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "agent_system.log"
}
