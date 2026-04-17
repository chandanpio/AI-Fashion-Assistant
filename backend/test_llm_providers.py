#!/usr/bin/env python3
"""
Test script to verify LLM provider configuration and test different models.
"""

import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

def test_provider(provider_name: str):
    """Test a specific LLM provider"""
    print(f"\n{'='*60}")
    print(f"Testing: {provider_name}")
    print('='*60)
    
    # Update environment
    os.environ["LLM_CLOUD_PROVIDER"] = provider_name
    
    try:
        # Reload settings with new provider
        from importlib import reload
        import config.settings
        reload(config.settings.settings.__class__)
        
        from generation.llm import get_llm
        
        print(f"✓ Importing LLM module successful")
        
        # Try to load the LLM
        llm = get_llm()
        print(f"✓ LLM initialized successfully")
        print(f"  Provider: {provider_name}")
        
        # Try a simple invocation
        response = llm.invoke("What is 2+2?")
        print(f"✓ Model response successful")
        print(f"  Response: {response.content[:100]}...")
        
        return True
    
    except ValueError as e:
        print(f"✗ Configuration error: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def check_env_vars():
    """Check which API keys are configured"""
    print("\n" + "="*60)
    print("Environment Variables Status")
    print("="*60)
    
    providers = {
        "Azure OpenAI": ["AZURE_OPENAI_API_KEY", "AZURE_OPENAI_API_BASE"],
        "OpenAI": ["OPENAI_API_KEY"],
        "Gemini": ["GEMINI_API_KEY"],
        "Claude": ["CLAUDE_API_KEY"],
    }
    
    for provider, keys in providers.items():
        status = "✓" if all(os.getenv(key) for key in keys) else "✗"
        print(f"{status} {provider:20} {', '.join(keys)}")


def show_current_config():
    """Show current configuration"""
    print("\n" + "="*60)
    print("Current Configuration")
    print("="*60)
    
    from config.settings import settings
    
    print(f"LLM Cloud Provider: {settings.LLM_CLOUD_PROVIDER}")
    print(f"Azure OpenAI Model: {settings.AZURE_OPENAI_MODEL}")
    print(f"OpenAI Model: {settings.OPENAI_MODEL}")
    print(f"Gemini Model: {settings.GEMINI_MODEL}")
    print(f"Claude Model: {settings.CLAUDE_MODEL}")
    print(f"Temperature: {settings.TEMPERATURE}")
    print(f"Max Tokens: {settings.MAX_NEW_TOKENS}")


def main():
    """Main test runner"""
    print("LLM Configuration Test Suite")
    print("=" * 60)
    
    # Check environment
    check_env_vars()
    
    # Show current config
    show_current_config()
    
    # Test current provider
    from config.settings import settings
    current_provider = settings.LLM_CLOUD_PROVIDER
    
    print(f"\nTesting current provider: {current_provider}")
    test_provider(current_provider)
    
    # Ask user which other providers to test
    print("\n" + "="*60)
    print("Additional Provider Tests")
    print("="*60)
    
    providers_to_test = {
        "azure_openai": "Azure OpenAI",
        "openai": "OpenAI",
        "gemini": "Gemini",
        "claude": "Claude",
    }
    
    for provider_key, provider_name in providers_to_test.items():
        if provider_key != current_provider:
            response = input(f"\nTest {provider_name}? (y/n): ").lower().strip()
            if response == "y":
                test_provider(provider_key)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nFatal error: {e}")
        sys.exit(1)
