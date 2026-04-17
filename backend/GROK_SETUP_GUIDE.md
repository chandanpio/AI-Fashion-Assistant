# Grok Model Support - Quick Start Guide

This guide explains how to set up and use xAI Grok models in your RAG system.

## What is Grok?

Grok is an AI model developed by xAI (Elon Musk's AI company). It's designed for reasoning and understanding, with strong capabilities for knowledge retrieval and analysis tasks - perfect for RAG systems.

**Key Features:**
- Strong reasoning capabilities
- Good for complex queries
- Competitive pricing
- OpenAI-compatible API (easy integration)

---

## Quick Setup (5 minutes)

### Step 1: Get Grok API Key

1. Visit [XAI Console](https://console.x.ai/)
2. Sign up or log in
3. Navigate to API keys section
4. Create a new API key
5. Copy your key (starts with `xai-`)

### Step 2: Update `.env`

```env
LLM_CLOUD_PROVIDER="grok"
GROK_API_KEY="xai-..."
GROK_MODEL="grok-beta"
```

Optional (uses defaults if omitted):
```env
GROK_API_BASE="https://api.x.ai/v1"  # Default endpoint
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

No additional packages needed - Grok uses OpenAI SDK which is already installed!

### Step 4: Restart Backend

```bash
# Stop any running instance
Ctrl+C

# Restart
python run.py
```

### Step 5: Test

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What is RAG and how does it work?", "user_id": "test"}'
```

Expected response from Grok:
```json
{
  "answer": "RAG (Retrieval-Augmented Generation) is...",
  "sources": [...]
}
```

---

## Available Grok Models

| Model | Capabilities | Best For | Speed |
|-------|--------------|----------|-------|
| `grok-beta` | General reasoning | Most use cases ⭐ | 🔄 Normal |
| `grok-vision-beta` | Reasoning + image understanding | Multi-modal tasks | 🔄 Normal |

### Example: Switch to Vision Model

```env
LLM_CLOUD_PROVIDER="grok"
GROK_API_KEY="xai-..."
GROK_MODEL="grok-vision-beta"
```

---

## Configuration Reference

### Full `.env` Example

```env
# Choose provider
LLM_CLOUD_PROVIDER="grok"

# Grok Configuration
GROK_API_KEY="xai-..."              # Required: Your xAI API key
GROK_MODEL="grok-beta"              # Optional: Model name (default: grok-beta)
GROK_API_BASE="https://api.x.ai/v1" # Optional: API endpoint
```

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROK_API_KEY` | ✅ Yes | - | Your xAI API key (get from console.x.ai) |
| `GROK_MODEL` | ❌ No | `grok-beta` | Model to use (grok-beta or grok-vision-beta) |
| `GROK_API_BASE` | ❌ No | `https://api.x.ai/v1` | API endpoint URL |

---

## Cost Breakdown

### Pricing (as of 2024)

```
Input tokens:  $5.00 per 1M tokens
Output tokens: $15.00 per 1M tokens
```

### Example Costs

| Scenario | Input | Output | Total |
|----------|-------|--------|-------|
| 1000 char doc + 100 char answer | ~200 tokens | ~25 tokens | ~$0.0015 |
| 10K doc + 500 char answer | ~2500 tokens | ~125 tokens | ~$0.015 |
| 100K doc + 2K answer | ~25K tokens | ~500 tokens | ~$0.15 |

**Tip:** For high-volume usage, consider:
- Caching documents between queries
- Using shorter model names (grok-beta vs full endpoint)
- Batching multiple queries

---

## Testing Different Models

### Test with Grok Beta

```python
import os
os.environ["LLM_CLOUD_PROVIDER"] = "grok"
os.environ["GROK_API_KEY"] = "xai-..."

from generation.llm import get_llm
llm = get_llm()
response = llm.invoke("What is machine learning?")
print(response.content)
```

### Test with Grok Vision

```python
import os
os.environ["LLM_CLOUD_PROVIDER"] = "grok"
os.environ["GROK_API_KEY"] = "xai-..."
os.environ["GROK_MODEL"] = "grok-vision-beta"

from generation.llm import get_llm
llm = get_llm()
# Can now process images in queries
```

### Use Test Script

```bash
python test_llm_providers.py
# Follow prompts to test Grok
```

---

## Troubleshooting

### ❌ "GROK_API_KEY environment variable not set"

**Solution:** Verify your `.env` file has:
```env
GROK_API_KEY="xai-..."  # Make sure there's no space before =
```

Then restart your backend.

### ❌ "Failed to load LLM with provider 'grok'"

**Common causes:**
1. Invalid API key
2. API key not from xAI (check you're using console.x.ai)
3. `.env` not loaded properly

**Fix:**
```bash
# Verify API key is valid at https://console.x.ai/
# Check .env file format
# Restart backend: python run.py
```

### ❌ "HTTP 401 Unauthorized"

**Solution:** Your API key is invalid or expired
- Log in to https://console.x.ai/
- Check your API key settings
- Create a new key if needed
- Update `.env` and restart

### ❌ "HTTP 429 Rate Limited"

**Solution:** You've exceeded rate limits
- Wait a few minutes
- Consider reducing request volume
- Contact xAI for higher limits if needed

### ❌ Slow responses

**Solution:** Try these optimizations:
1. Use `grok-beta` (faster than `grok-vision-beta`)
2. Reduce document size (fewer tokens to process)
3. Enable caching if available

---

## Comparing Grok with Other Models

### Grok vs Gemini Flash

```
                Grok-beta       Gemini-Flash
Cost            $5/$15 per 1M   $0.075/$0.30 per 1M
Speed           🔄 Normal       ⚡ Fast
Reasoning       ✅ Strong       ✅ Good
Best For        Complex tasks   Simple queries
```

**Choose Grok if:** You need strong reasoning for complex RAG queries
**Choose Gemini:** You need maximum cost efficiency

### Grok vs Claude

```
                Grok-beta       Claude-Sonnet
Cost            $5/$15 per 1M   $3/$15 per 1M
Context         128K            200K
Speed           🔄 Normal       🔄 Normal
Best For        Reasoning       Long documents
```

---

## Integration with RAG Pipeline

Grok works seamlessly with your RAG system:

```python
# 1. Documents are chunked and embedded (no change needed)
# 2. User query retrieves relevant chunks (no change needed)
# 3. Grok processes the context + query (uses Grok model)
# 4. Answer is returned to user (no change needed)

# Only the LLM provider changes - everything else stays the same!
```

Example flow:
```
User Query
    ↓
Retriever (finds relevant docs)
    ↓
Context + Query → Grok Model (LLM)
    ↓
Answer + Sources
```

---

## Advanced Configuration

### Custom API Endpoint

```env
LLM_CLOUD_PROVIDER="grok"
GROK_API_KEY="xai-..."
GROK_API_BASE="https://custom.endpoint/v1"
```

### Multiple Models

Switch between models without restarting:

```python
import os
# Switch to Grok
os.environ["LLM_CLOUD_PROVIDER"] = "grok"
os.environ["GROK_API_KEY"] = "..."
```

### System Prompt

Customize Grok's behavior (if supported):

```python
from generation.chain import RAGChain
from generation.llm import get_llm

llm = get_llm()
# Grok will follow standard RAG prompt
chain = RAGChain(llm=llm)
```

---

## FAQ

**Q: Do I need to install anything extra for Grok?**
A: No! Grok uses the same OpenAI SDK already in your requirements.txt

**Q: Is Grok better than other models?**
A: Grok is great for reasoning-heavy tasks. For pure speed and cost, Gemini Flash is unbeatable.

**Q: Can I switch between Grok and other models?**
A: Yes! Just change `LLM_CLOUD_PROVIDER` in `.env` and restart.

**Q: What's the difference between grok-beta and grok-vision-beta?**
A: Vision can understand images; beta is text-only. Use beta unless you need image analysis.

**Q: How much context can Grok handle?**
A: 128K tokens (about 500 pages of text)

**Q: Can I use Grok with my existing documents?**
A: Absolutely! No changes needed to document processing.

---

## Getting Help

- **xAI Docs:** https://docs.x.ai/
- **API Status:** https://status.x.ai/
- **Report Issues:** https://console.x.ai/ (support section)

---

## Next Steps

1. ✅ Get API key from https://console.x.ai/
2. ✅ Update `.env` with `GROK_API_KEY`
3. ✅ Set `LLM_CLOUD_PROVIDER="grok"`
4. ✅ Restart backend: `python run.py`
5. ✅ Test with curl or Python
6. ✅ Enjoy using Grok for RAG! 🚀

Happy querying! 🎉
