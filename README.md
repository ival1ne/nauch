# Agent-Based Testing System with DeepSeek AI

Automated API testing system using AI agents and DeepSeek API.

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd nauch
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API key:**
   
   You need to set up your DeepSeek API key. You can get it from [DeepSeek API](https://platform.deepseek.com/).
   
   **Option 1: Use setup script (recommended):**
   ```bash
   python setup_deepseek_key.py
   ```
   This will create a `.env` file with your API key (the file is automatically ignored by Git).
   
   **Option 2: Set environment variable manually:**
   
   Windows PowerShell:
   ```powershell
   $env:DEEPSEEK_API_KEY="your-api-key-here"
   ```
   
   Windows CMD:
   ```cmd
   set DEEPSEEK_API_KEY=your-api-key-here
   ```
   
   Linux/Mac:
   ```bash
   export DEEPSEEK_API_KEY="your-api-key-here"
   ```
   
   **Option 3: Create `.env` file manually:**
   Create a `.env` file in the project root:
   ```
   DEEPSEEK_API_KEY=your-api-key-here
   ```

4. **Run the system:**
   ```bash
   python demo_with_local_model.py
   ```

5. **Test all tools:**
   ```bash
   python test_all_tools.py
   ```

## Project Structure

```
.
├── agents/              # Agent logic
│   ├── base_agent.py   # Base agent class
│   ├── testing_agent.py # Agent implementations
│   └── model_integration.py # DeepSeek API integration
├── tools/               # Tools for agents
│   ├── endpoint_tester.py      # Endpoint testing
│   ├── automated_tester.py     # Automated testing
│   ├── monitoring_tester.py    # Service monitoring
│   ├── json_schema_validator.py # JSON schema validation
│   └── performance_checker.py  # Performance checking
├── prompts/             # Prompts
│   └── system_prompts.py # System prompts for agents
├── config.py           # System configuration
├── demo_with_local_model.py # Main file to run
└── requirements.txt    # Dependencies
```

## Available Tools

1. **test_endpoint** - API endpoint testing
2. **run_automated_tests** - Run automated tests
3. **check_health** - Service health checks
4. **validate_json_schema** - JSON schema validation for responses
5. **check_performance** - Endpoint performance checking
6. **compare_endpoints** - Compare two API endpoints (response times, status codes, content)
7. **batch_test** - Test multiple endpoints in batch
8. **check_security** - Check API security (HTTPS, security headers, sensitive data)
9. **compare_responses** - Compare API responses with expected or previous responses
10. **check_api_coverage** - Analyze test coverage of API endpoints

## Configuration

Settings are in `config.py`. DeepSeek API is used by default.

### Supported Models

The system supports multiple LLM providers. You can change the model in `config.py`:

- **deepseek** (default) - DeepSeek API
  - Models: `deepseek-chat`, `deepseek-coder`, `deepseek-chat-32k`
  - Requires: API key from [DeepSeek Platform](https://platform.deepseek.com/)
  
- **groq** - Groq API (fast, free tier available)
  - Models: `llama-3.3-70b-versatile`
  - Requires: API key from [Groq Console](https://console.groq.com/)
  - Set: `GROQ_API_KEY` environment variable
  
- **huggingface** - Hugging Face Inference API
  - Models: `mistralai/Mistral-7B-Instruct-v0.2`
  - Requires: API key from [Hugging Face](https://huggingface.co/)
  - Set: `HUGGINGFACE_API_KEY` environment variable
  
- **together** - Together.ai API
  - Models: `mistralai/Mixtral-8x7B-Instruct-v0.1`
  - Requires: API key from [Together.ai](https://api.together.xyz/)
  - Set: `TOGETHER_API_KEY` environment variable
  
- **gguf** - Local model (requires llama-cpp-python)
  - Requires: GGUF model file in `results/model.gguf`
  - Install: `pip install llama-cpp-python`
  
- **openai** - OpenAI API
  - Requires: API key from [OpenAI](https://platform.openai.com/)
  - Set: `OPENAI_API_KEY` environment variable

To change the model, edit `config.py`:
```python
MODEL_CONFIG = {
    "type": "groq",  # Change to "groq", "huggingface", etc.
    # ... other settings
}
```

## Usage Examples

```python
from agents import TestingAgent
from agents.model_integration import create_model_handler
from config import MODEL_CONFIG

# Create model handler
handler = create_model_handler(
    model_type=MODEL_CONFIG["type"],
    api_key=MODEL_CONFIG["api_key"],
    base_url=MODEL_CONFIG["base_url"],
    model=MODEL_CONFIG["model"]
)

# Create agent
agent = TestingAgent(model_handler=handler)

# Use
response = agent.process_request("Test endpoint GET https://api.example.com/users")
```

## Requirements

- Python 3.7+
- Required packages (installed via `requirements.txt`):
  - `openai>=1.0.0` - For DeepSeek API (OpenAI-compatible)
  - `requests>=2.31.0` - For HTTP requests
  - `pytest>=7.4.0` - For automated testing
  - `python-dotenv>=1.0.0` - For loading `.env` files

- Optional packages (for other providers):
  - `groq>=0.4.0` - For Groq API
  - `llama-cpp-python>=0.2.100` - For local GGUF models

Installation:
```bash
pip install -r requirements.txt
```

## Troubleshooting

**Problem: API key not found**
- Make sure you've run `python setup_deepseek_key.py` or set the `DEEPSEEK_API_KEY` environment variable
- Check that `.env` file exists in the project root (if using .env method)

**Problem: Module not found**
- Run `pip install -r requirements.txt` to install all dependencies

**Problem: Connection error**
- Check your internet connection
- Verify your API key is correct
- For DeepSeek: ensure you're using the correct `base_url` in `config.py`
