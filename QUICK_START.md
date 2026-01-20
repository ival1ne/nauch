# Quick Start

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure API Key (First Time)

```bash
python setup_deepseek_key.py
```

Enter your DeepSeek API key (get it at https://platform.deepseek.com/)

## Step 3: Run the Service

### Main file to work with:
```bash
python demo_with_local_model.py
```

This file:
- Initializes the agent system
- Shows all available tools
- Runs demonstration tests
- Allows interaction with the system

### Testing all tools:
```bash
python test_all_tools.py
```

This file:
- Tests all 10 tools sequentially
- Checks their functionality
- Shows test results

## What Happens When Running

1. **demo_with_local_model.py**:
   - Loads configuration from `config.py`
   - Checks for API key presence
   - Creates model handler (DeepSeek API)
   - Initializes agent with 10 tools
   - Executes demonstration requests
   - Shows work results

2. **test_all_tools.py**:
   - Tests each of the 10 tools
   - Uses public API for testing
   - Shows status of each test

## Launch Structure

```
setup_deepseek_key.py  →  Configuration (one time)
         ↓
demo_with_local_model.py  →  Main service
         ↓
test_all_tools.py  →  Functionality check (optional)
```

## If Something Doesn't Work

1. **Error "API key not found"**:
   - Run: `python setup_deepseek_key.py`
   - Or set environment variable: `$env:DEEPSEEK_API_KEY="your-key"`

2. **Error "Module not found"**:
   - Install dependencies: `pip install -r requirements.txt`

3. **Connection error**:
   - Check internet connection
   - Verify API key correctness
   - Check `base_url` in `config.py`

