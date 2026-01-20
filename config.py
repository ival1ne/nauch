from pathlib import Path
import os

BASE_DIR = Path(__file__).parent
AGENTS_DIR = BASE_DIR / "agents"
TOOLS_DIR = BASE_DIR / "tools"
PROMPTS_DIR = BASE_DIR / "prompts"
DATA_DIR = BASE_DIR / "data"

MODEL_PATH = BASE_DIR / "results" / "model.gguf"

def load_env_file():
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
            pass

load_env_file()

MODEL_CONFIG = {
    "type": "deepseek",
    "model_path": str(MODEL_PATH.absolute()) if MODEL_PATH.exists() else None,
    "model": "deepseek-chat",
    "base_url": "https://api.deepseek.com/v1",
    "api_key": None,
    "temperature": 0.7,
    "max_tokens": 2000,
    "top_p": 0.9,
    "timeout": 600,
    "n_gpu_layers": -1,
    "n_ctx": 4096,
    "n_threads": None,
    "verbose": False
}

MODEL_CONFIG["api_key"] = os.getenv("DEEPSEEK_API_KEY")

TESTING_CONFIG = {
    "default_timeout": 10,
    "default_base_url": "",
    "pytest_timeout": 300,
    "enable_json_reports": True
}

MONITORING_CONFIG = {
    "default_interval": 60,
    "default_timeout": 5,
    "enable_logging": True
}

LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "agent_system.log"
}
