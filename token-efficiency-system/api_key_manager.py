"""
API Key Manager
Securely manages API keys for LLM services
"""

import json
import os
import hashlib
from pathlib import Path
from typing import Dict, List, Optional


class APIKeyManager:
    """Manages API keys securely"""
    
    def __init__(self, storage_path: str = "api_keys.json", master_key: Optional[str] = None):
        self.storage_path = Path(storage_path)
        self.master_key = master_key or os.environ.get("TOKEN_SYSTEM_MASTER_KEY", "default_master_key")
        self.keys: Dict[str, str] = {}
        self.load_keys()
    
    def _hash_key(self, key: str) -> str:
        """Hash an API key for secure storage"""
        return hashlib.sha256(key.encode()).hexdigest()[:16]
    
    def _encrypt_key(self, key: str) -> str:
        """Simple XOR encryption (use proper encryption in production)"""
        # Note: In production, use proper encryption like cryptography library
        encrypted = []
        for i, char in enumerate(key):
            encrypted.append(chr(ord(char) ^ ord(self.master_key[i % len(self.master_key)])))
        return ''.join(encrypted)
    
    def _decrypt_key(self, encrypted_key: str) -> str:
        """Decrypt an API key"""
        decrypted = []
        for i, char in enumerate(encrypted_key):
            decrypted.append(chr(ord(char) ^ ord(self.master_key[i % len(self.master_key)])))
        return ''.join(decrypted)
    
    def load_keys(self):
        """Load API keys from storage"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    self.keys = {k: self._decrypt_key(v) for k, v in data.items()}
            except Exception as e:
                print(f"Error loading API keys: {e}")
    
    def save_keys(self):
        """Save API keys to storage"""
        try:
            encrypted_keys = {k: self._encrypt_key(v) for k, v in self.keys.items()}
            with open(self.storage_path, 'w') as f:
                json.dump(encrypted_keys, f)
        except Exception as e:
            print(f"Error saving API keys: {e}")
    
    def add_key(self, name: str, api_key: str):
        """Add a new API key"""
        self.keys[name] = api_key
        self.save_keys()
        print(f"API key '{name}' added successfully!")
    
    def get_key(self, name: str) -> Optional[str]:
        """Get an API key by name"""
        return self.keys.get(name)
    
    def remove_key(self, name: str):
        """Remove an API key"""
        if name in self.keys:
            del self.keys[name]
            self.save_keys()
            print(f"API key '{name}' removed successfully!")
        else:
            print(f"API key '{name}' not found!")
    
    def list_keys(self) -> List[str]:
        """List all API key names (not the keys themselves)"""
        return list(self.keys.keys())
    
    def get_key_hash(self, name: str) -> Optional[str]:
        """Get a hashed version of the key for display"""
        key = self.keys.get(name)
        if key:
            return self._hash_key(key)
        return None
    
    def validate_key(self, name: str) -> bool:
        """Check if an API key exists"""
        return name in self.keys
    
    def update_key(self, name: str, new_key: str):
        """Update an existing API key"""
        if name in self.keys:
            self.keys[name] = new_key
            self.save_keys()
            print(f"API key '{name}' updated successfully!")
        else:
            print(f"API key '{name}' not found! Use add_key to create it.")
    
    def clear_all_keys(self):
        """Clear all API keys (use with caution)"""
        self.keys = {}
        self.save_keys()
        print("All API keys have been cleared!")


class LLMProvider:
    """Base class for LLM providers"""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key
        self.model = model
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text (placeholder - use tiktoken in production)"""
        return len(text) // 4
    
    def estimate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Estimate cost (placeholder - implement provider-specific pricing)"""
        return 0.0


class OpenAIProvider(LLMProvider):
    """OpenAI API provider"""
    
    PRICING = {
        "gpt-4": {"prompt": 0.03, "completion": 0.06},  # per 1K tokens
        "gpt-4-turbo": {"prompt": 0.01, "completion": 0.03},
        "gpt-3.5-turbo": {"prompt": 0.001, "completion": 0.002},
    }
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        super().__init__(api_key, model)
    
    def estimate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Estimate cost for OpenAI API"""
        pricing = self.PRICING.get(self.model, self.PRICING["gpt-3.5-turbo"])
        prompt_cost = (prompt_tokens / 1000) * pricing["prompt"]
        completion_cost = (completion_tokens / 1000) * pricing["completion"]
        return prompt_cost + completion_cost


class AnthropicProvider(LLMProvider):
    """Anthropic Claude API provider"""
    
    PRICING = {
        "claude-3-opus": {"prompt": 0.015, "completion": 0.075},
        "claude-3-sonnet": {"prompt": 0.003, "completion": 0.015},
        "claude-3-haiku": {"prompt": 0.00025, "completion": 0.00125},
    }
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet"):
        super().__init__(api_key, model)
    
    def estimate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Estimate cost for Anthropic API"""
        pricing = self.PRICING.get(self.model, self.PRICING["claude-3-sonnet"])
        prompt_cost = (prompt_tokens / 1000) * pricing["prompt"]
        completion_cost = (completion_tokens / 1000) * pricing["completion"]
        return prompt_cost + completion_cost


# Example usage
if __name__ == "__main__":
    # Create API key manager
    manager = APIKeyManager()
    
    # Add some API keys (in real usage, get these from environment variables)
    # manager.add_key("openai", os.environ.get("OPENAI_API_KEY", ""))
    # manager.add_key("anthropic", os.environ.get("ANTHROPIC_API_KEY", ""))
    
    # Demo with sample keys
    print("API Key Manager Demo")
    print("="*50)
    
    # List keys
    print(f"\nStored API keys: {manager.list_keys()}")
    
    # Test provider cost estimation
    openai = OpenAIProvider("sample_key", "gpt-3.5-turbo")
    cost = openai.estimate_cost(100, 50)
    print(f"\nOpenAI Cost Estimate (100 prompt + 50 completion tokens): ${cost:.6f}")
    
    anthropic = AnthropicProvider("sample_key", "claude-3-sonnet")
    cost = anthropic.estimate_cost(100, 50)
    print(f"Anthropic Cost Estimate (100 prompt + 50 completion tokens): ${cost:.6f}")
