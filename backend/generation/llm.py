import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from langchain_community.llms import HuggingFacePipeline
from langchain.chat_models import init_chat_model
from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic

from config.settings import settings


def load_local_llm():
    """Load a local LLM from Hugging Face"""
    tokenizer = AutoTokenizer.from_pretrained(
        settings.LLM_MODEL_NAME,
        use_fast=True
    )

    model = AutoModelForCausalLM.from_pretrained(
        settings.LLM_MODEL_NAME,
        device_map="auto" if settings.LLM_DEVICE == "cuda" else None,
        torch_dtype=torch.float16 if settings.LLM_DEVICE == "cuda" else torch.float32,
    )

    gen_pipeline = pipeline(
        task="text-generation",
        model=model,
        tokenizer=tokenizer,
        max_new_tokens=settings.MAX_NEW_TOKENS,
        temperature=settings.TEMPERATURE,
        do_sample=False,
        return_full_text=False,
    )

    return HuggingFacePipeline(pipeline=gen_pipeline)


def load_azure_openai_llm():
    """Load Azure OpenAI ChatGPT models"""
    if not settings.AZURE_OPENAI_API_KEY:
        raise ValueError("AZURE_OPENAI_API_KEY environment variable not set")
    
    return AzureChatOpenAI(
        api_key=settings.AZURE_OPENAI_API_KEY,
        api_version=settings.AZURE_OPENAI_API_VERSION,
        azure_endpoint=settings.AZURE_OPENAI_API_BASE,
        model=settings.AZURE_OPENAI_MODEL,
        temperature=settings.TEMPERATURE,
        max_tokens=settings.MAX_NEW_TOKENS,
    )


def load_openai_llm():
    """Load OpenAI ChatGPT models"""
    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY environment variable not set")
    
    return ChatOpenAI(
        api_key=settings.OPENAI_API_KEY,
        model=settings.OPENAI_MODEL,
        temperature=settings.TEMPERATURE,
        max_tokens=settings.MAX_NEW_TOKENS,
    )


def load_gemini_llm():
    """Load Google Gemini models (Flash or Pro)"""
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY environment variable not set")
    
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,  # gemini-1.5-pro, gemini-1.5-flash, etc.
        google_api_key=settings.GEMINI_API_KEY,
        temperature=settings.TEMPERATURE,
        max_tokens=settings.MAX_NEW_TOKENS,
    )


def load_claude_llm():
    """Load Anthropic Claude models"""
    if not settings.CLAUDE_API_KEY:
        raise ValueError("CLAUDE_API_KEY environment variable not set")
    
    return ChatAnthropic(
        api_key=settings.CLAUDE_API_KEY,
        model=settings.CLAUDE_MODEL,  # claude-3-opus, claude-3-sonnet, claude-3-haiku, etc.
        temperature=settings.TEMPERATURE,
        max_tokens=settings.MAX_NEW_TOKENS,
    )


def load_grok_llm():
    """Load xAI Grok models"""
    if not settings.GROK_API_KEY:
        raise ValueError("GROK_API_KEY environment variable not set")
    
    return ChatOpenAI(
        api_key=settings.GROK_API_KEY,
        model=settings.GROK_MODEL,  # grok-beta, grok-vision-beta, etc.
        base_url=settings.GROK_API_BASE,
        temperature=settings.TEMPERATURE,
        max_tokens=settings.MAX_NEW_TOKENS,
    )


def load_cloud_llm():
    """Legacy method: Load cloud LLM based on CLOUD_LLM_PROVIDER setting"""
    provider = settings.CLOUD_LLM_PROVIDER.lower()
    
    if provider == "azure_openai":
        return load_azure_openai_llm()
    elif provider == "openai":
        return load_openai_llm()
    elif provider == "gemini":
        return load_gemini_llm()
    elif provider == "claude":
        return load_claude_llm()
    elif provider == "grok":
        return load_grok_llm()
    else:
        raise ValueError(f"Unsupported CLOUD_LLM_PROVIDER: {provider}")


def get_llm():
    """
    Get an LLM instance based on LLM_CLOUD_PROVIDER setting.
    
    Supported providers:
    - "azure_openai": Azure OpenAI (requires AZURE_OPENAI_* env vars)
    - "openai": OpenAI (requires OPENAI_API_KEY)
    - "gemini": Google Gemini (requires GEMINI_API_KEY)
    - "claude": Anthropic Claude (requires CLAUDE_API_KEY)
    - "grok": xAI Grok (requires GROK_API_KEY)
    - "local": Local HuggingFace model (requires LLM_MODEL_NAME)
    """
    provider = settings.LLM_CLOUD_PROVIDER.lower()
    
    try:
        if provider == "local":
            return load_local_llm()
        elif provider == "azure_openai":
            return load_azure_openai_llm()
        elif provider == "openai":
            return load_openai_llm()
        elif provider == "gemini":
            return load_gemini_llm()
        elif provider == "claude":
            return load_claude_llm()
        elif provider == "grok":
            return load_grok_llm()
        else:
            raise ValueError(f"Invalid LLM_CLOUD_PROVIDER: {provider}")
    except Exception as e:
        raise RuntimeError(f"Failed to load LLM with provider '{provider}': {str(e)}")


