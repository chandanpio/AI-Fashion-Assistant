# Multi-Model LLM Configuration Guide

This guide explains how to configure and switch between different LLM providers in your RAG system.

## Quick Setup

### Current Setup
Your system is currently configured to use **Azure OpenAI**. This is set in your `.env` file:

```env
LLM_CLOUD_PROVIDER="azure_openai"
AZURE_OPENAI_API_KEY="..."
AZURE_OPENAI_API_BASE="..."
AZURE_OPENAI_API_VERSION="2024-12-01-preview"
AZURE_OPENAI_MODEL="gpt-4o-mini"
```

---

## Switching Between Providers

### 1. **Google Gemini** (Recommended for cost-efficiency)

**Prerequisites:**
- Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)

**Configuration (.env):**
```env
LLM_CLOUD_PROVIDER="gemini"
GEMINI_API_KEY="AIzaSy..."
GEMINI_MODEL="gemini-1.5-pro"
```

**Available Models:**
- `gemini-1.5-pro` - Most capable, best for complex reasoning
- `gemini-1.5-flash` - Faster, cheaper, good for simple queries
- `gemini-1.5-flash-8b` - Ultra-fast, lowest latency

---

### 2. **OpenAI** (GPT models)

**Prerequisites:**
- Create account at [OpenAI Platform](https://platform.openai.com/)
- Get API key from settings

**Configuration (.env):**
```env
LLM_CLOUD_PROVIDER="openai"
OPENAI_API_KEY="sk-..."
OPENAI_MODEL="gpt-4o-mini"
```

**Available Models:**
- `gpt-4o` - Latest, most capable
- `gpt-4o-mini` - Cheaper, good for RAG
- `gpt-4-turbo` - Previous generation, still powerful
- `gpt-3.5-turbo` - Budget option

---

### 3. **Anthropic Claude** (Good for long context)

**Prerequisites:**
- Create account at [Anthropic Console](https://console.anthropic.com/)
- Get API key from settings

**Configuration (.env):**
```env
LLM_CLOUD_PROVIDER="claude"
CLAUDE_API_KEY="sk-ant-..."
CLAUDE_MODEL="claude-3-5-sonnet-20241022"
```

**Available Models:**
- `claude-3-5-sonnet-20241022` - Latest, best balance
- `claude-3-opus` - Most capable (slower, expensive)
- `claude-3-sonnet` - Good balance
- `claude-3-haiku` - Fastest, cheapest

---

### 4. **xAI Grok** (High-reasoning model)

**Prerequisites:**
- Create account at [XAI Console](https://console.x.ai/)
- Get API key from settings

**Configuration (.env):**
```env
LLM_CLOUD_PROVIDER="grok"
GROK_API_KEY="xai-..."
GROK_MODEL="grok-beta"
```

**Available Models:**
- `grok-beta` - General purpose, reasoning focused
- `grok-vision-beta` - Vision capabilities, can analyze images

---

### 5. **Azure OpenAI** (Current setup)

**Prerequisites:**
- Azure subscription with OpenAI service deployed
- Get credentials from Azure Portal

**Configuration (.env):**
```env
LLM_CLOUD_PROVIDER="azure_openai"
AZURE_OPENAI_API_KEY="..."
AZURE_OPENAI_API_BASE="https://xxx.openai.azure.com/"
AZURE_OPENAI_API_VERSION="2024-12-01-preview"
AZURE_OPENAI_MODEL="gpt-4o-mini"
```

---

### 6. **Local LLM** (On-device inference)

**Prerequisites:**
- Install required packages
- Download model locally (uses ~8-15GB disk space)

**Configuration (.env):**
```env
LLM_CLOUD_PROVIDER="local"
LLM_MODEL_NAME="mistralai/Mistral-7B-Instruct-v0.2"
LLM_DEVICE="cpu"  # or "cuda" for GPU
```

**Available Models:**
- `mistralai/Mistral-7B-Instruct-v0.2`
- `meta-llama/Llama-2-7b-chat-hf`
- Any HuggingFace model ID

---

## Configuration Files

### `.env` File Structure
```
# Legacy Azure config (backward compatible)
CLOUD_API_KEY="..."
CLOUD_API_BASE="..."
CLOUD_MODEL_NAME="..."

# New Multi-Provider Config
LLM_CLOUD_PROVIDER="gemini"  # PRIMARY: Choose your provider here

# Azure OpenAI
AZURE_OPENAI_API_KEY="..."
AZURE_OPENAI_API_BASE="..."
AZURE_OPENAI_MODEL="..."

# OpenAI
OPENAI_API_KEY="..."
OPENAI_MODEL="..."

# Google Gemini
GEMINI_API_KEY="..."
GEMINI_MODEL="..."

# Anthropic Claude
CLAUDE_API_KEY="..."
CLAUDE_MODEL="..."
```

### `config/settings.py`
Contains default values and environment variable mappings:
- `LLM_CLOUD_PROVIDER` - Which provider to use (default: "azure_openai")
- `GEMINI_MODEL` - Default Gemini model (default: "gemini-1.5-pro")
- `OPENAI_MODEL` - Default OpenAI model (default: "gpt-4o-mini")
- `CLAUDE_MODEL` - Default Claude model (default: "claude-3-5-sonnet-20241022")
- `TEMPERATURE` - Response creativity (0.0-2.0)
- `MAX_NEW_TOKENS` - Max response length

### `generation/llm.py`
Contains provider-specific loaders:
- `load_azure_openai_llm()` - Azure OpenAI initialization
- `load_openai_llm()` - OpenAI API initialization
- `load_gemini_llm()` - Google Gemini initialization
- `load_claude_llm()` - Anthropic Claude initialization
- `load_local_llm()` - Local HuggingFace model initialization
- `get_llm()` - Main factory function (routes to correct provider)

---

## Cost Comparison (Approximate as of 2024)

| Provider | Model | Input/1K tokens | Output/1K tokens | Speed | Context |
|----------|-------|-----------------|------------------|-------|---------|
| **Gemini** | Flash | $0.075 | $0.30 | ⚡ Fast | 1M |
| **Gemini** | Pro | $1.50 | $6.00 | 🔄 Normal | 1M |
| **OpenAI** | GPT-4o-mini | $0.15 | $0.60 | 🔄 Normal | 128K |
| **OpenAI** | GPT-4o | $5.00 | $15.00 | 🔄 Normal | 128K |
| **Claude** | Haiku | $0.80 | $4.00 | ⚡ Fast | 200K |
| **Claude** | Sonnet | $3.00 | $15.00 | 🔄 Normal | 200K |
| **Claude** | Opus | $15.00 | $75.00 | 🐌 Slow | 200K |
| **Grok** | Grok-beta | $5.00 | $15.00 | 🔄 Normal | 128K |

---

## Example: Switch to Gemini

### Step 1: Get API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key

### Step 2: Update `.env`
```env
LLM_CLOUD_PROVIDER="gemini"
GEMINI_API_KEY="AIzaSy..."
GEMINI_MODEL="gemini-1.5-flash"  # Use Flash for faster, cheaper responses
```

### Step 3: Restart Backend
```bash
# Stop any running instance (Ctrl+C)
# Restart
python run.py
```

### Step 4: Test
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What is AI?", "user_id": "test"}'
```

---

## Environment Variables Reference

### Azure OpenAI
```env
AZURE_OPENAI_API_KEY         # Required: Your Azure OpenAI API key
AZURE_OPENAI_API_BASE        # Required: Your Azure endpoint URL
AZURE_OPENAI_API_VERSION     # Optional: API version (default: 2024-02-15-preview)
AZURE_OPENAI_MODEL           # Optional: Model name (default: gpt-4o-mini)
```

### OpenAI
```env
OPENAI_API_KEY               # Required: Your OpenAI API key
OPENAI_MODEL                 # Optional: Model name (default: gpt-4o-mini)
```

### Google Gemini
```env
GEMINI_API_KEY               # Required: Your Google AI API key
GEMINI_MODEL                 # Optional: Model name (default: gemini-1.5-pro)
```

### Anthropic Claude
```env
CLAUDE_API_KEY               # Required: Your Anthropic API key
CLAUDE_MODEL                 # Optional: Model name (default: claude-3-5-sonnet-20241022)
```

### xAI Grok
```env
GROK_API_KEY                 # Required: Your xAI API key
GROK_MODEL                   # Optional: Model name (default: grok-beta)
GROK_API_BASE                # Optional: API endpoint (default: https://api.x.ai/v1)
```

### Local LLM
```env
LLM_MODEL_NAME               # Required: HuggingFace model ID
LLM_DEVICE                   # Optional: "cpu" or "cuda"
```

---

## Troubleshooting

### "API key not set" Error
**Solution:** Make sure you've set the correct environment variable in `.env`:
```env
GEMINI_API_KEY="AIzaSy..."  # Not GEMINI_API_KEY=
```

### "Model not found" Error
**Solution:** Check the model name is correct. Run:
```python
from config.settings import settings
print(f"Provider: {settings.LLM_CLOUD_PROVIDER}")
print(f"Model: {settings.GEMINI_MODEL}")
```

### Slow Responses
**Solution:** Use a faster model:
- Gemini: Switch to `gemini-1.5-flash`
- OpenAI: Use `gpt-4o-mini` instead of `gpt-4o`
- Claude: Use `claude-3-haiku` instead of `claude-3-opus`

### High Costs
**Solution:** Use a cheaper model:
- **Gemini Flash** - $0.075/$0.30 per 1K tokens
- **GPT-4o-mini** - $0.15/$0.60 per 1K tokens
- **Claude Haiku** - $0.80/$4.00 per 1K tokens

---

## Dynamic Model Switching (Code)

You can also change models programmatically:

```python
import os
os.environ["LLM_CLOUD_PROVIDER"] = "gemini"
os.environ["GEMINI_API_KEY"] = "AIzaSy..."

from generation.llm import get_llm
llm = get_llm()  # Will load Gemini
```

---

## Next Steps

1. **Choose a provider** based on your needs and budget
2. **Get an API key** from the provider
3. **Update `.env`** with your credentials
4. **Install dependencies**: `pip install -r requirements.txt`
5. **Restart backend** and test

For questions or issues, check the provider-specific documentation:
- [Google Gemini API Docs](https://ai.google.dev/)
- [OpenAI API Docs](https://platform.openai.com/docs/)
- [Anthropic Claude Docs](https://docs.anthropic.com/)
- [Azure OpenAI Docs](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
