"""
Cache Manager
Caches API responses to reduce redundant API calls and save tokens
"""

import hashlib
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional


class CacheManager:
    """Manages caching of API responses to reduce token usage"""
    
    def __init__(self, storage_path: str = "cache", ttl_hours: int = 24):
        self.storage_path = Path(storage_path)
        self.ttl = timedelta(hours=ttl_hours)
        self.cache: Dict[str, Dict] = {}
        self.stats = {
            "hits": 0,
            "misses": 0,
            "saves": 0
        }
        
        # Create storage directory if it doesn't exist
        self.storage_path.mkdir(exist_ok=True)
        self.cache_file = self.storage_path / "cache_data.json"
        self.load_cache()
    
    def _generate_key(self, prompt: str, model: str, **kwargs) -> str:
        """Generate a cache key from prompt and parameters"""
        # Create a deterministic string from inputs
        key_data = f"{prompt}:{model}:{json.dumps(kwargs, sort_keys=True)}"
        return hashlib.sha256(key_data.encode()).hexdigest()
    
    def _is_expired(self, timestamp: str) -> bool:
        """Check if a cache entry has expired"""
        try:
            entry_time = datetime.fromisoformat(timestamp)
            return datetime.now() - entry_time > self.ttl
        except:
            return True
    
    def load_cache(self):
        """Load cache from storage"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    self.cache = json.load(f)
                    
                    # Remove expired entries
                    expired_keys = [k for k, v in self.cache.items() 
                                   if self._is_expired(v.get("timestamp", ""))]
                    for key in expired_keys:
                        del self.cache[key]
                        
            except Exception as e:
                print(f"Error loading cache: {e}")
                self.cache = {}
    
    def save_cache(self):
        """Save cache to storage"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f, indent=2)
        except Exception as e:
            print(f"Error saving cache: {e}")
    
    def get(self, prompt: str, model: str, **kwargs) -> Optional[Dict]:
        """Get a cached response"""
        key = self._generate_key(prompt, model, **kwargs)
        
        if key in self.cache:
            entry = self.cache[key]
            
            # Check if expired
            if self._is_expired(entry.get("timestamp", "")):
                del self.cache[key]
                self.save_cache()
                self.stats["misses"] += 1
                return None
            
            self.stats["hits"] += 1
            return entry.get("response")
        
        self.stats["misses"] += 1
        return None
    
    def set(self, prompt: str, model: str, response: Any, **kwargs):
        """Store a response in cache"""
        key = self._generate_key(prompt, model, **kwargs)
        
        self.cache[key] = {
            "prompt": prompt,
            "model": model,
            "response": response,
            "timestamp": datetime.now().isoformat(),
            "kwargs": kwargs
        }
        
        self.stats["saves"] += 1
        self.save_cache()
    
    def invalidate(self, prompt: str, model: str, **kwargs):
        """Invalidate a specific cache entry"""
        key = self._generate_key(prompt, model, **kwargs)
        if key in self.cache:
            del self.cache[key]
            self.save_cache()
            print(f"Cache entry invalidated")
        else:
            print(f"Cache entry not found")
    
    def clear_expired(self):
        """Clear all expired cache entries"""
        expired_keys = [k for k, v in self.cache.items() 
                       if self._is_expired(v.get("timestamp", ""))]
        for key in expired_keys:
            del self.cache[key]
        
        if expired_keys:
            self.save_cache()
            print(f"Cleared {len(expired_keys)} expired cache entries")
        else:
            print("No expired cache entries to clear")
    
    def clear_all(self):
        """Clear all cache entries"""
        self.cache = {}
        self.save_cache()
        self.stats = {"hits": 0, "misses": 0, "saves": 0}
        print("All cache cleared")
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        total_requests = self.stats["hits"] + self.stats["misses"]
        hit_rate = (self.stats["hits"] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "hits": self.stats["hits"],
            "misses": self.stats["misses"],
            "saves": self.stats["saves"],
            "total_requests": total_requests,
            "hit_rate": round(hit_rate, 2),
            "cached_entries": len(self.cache)
        }
    
    def estimate_token_savings(self) -> Dict:
        """Estimate token savings from caching"""
        # Assuming average cached response saves ~100 tokens per hit
        tokens_saved_per_hit = 100
        total_tokens_saved = self.stats["hits"] * tokens_saved_per_hit
        
        # Estimate cost savings (assuming $0.002 per 1K tokens for completion)
        cost_per_1k_tokens = 0.002
        estimated_cost_saved = (total_tokens_saved / 1000) * cost_per_1k_tokens
        
        return {
            "estimated_tokens_saved": total_tokens_saved,
            "estimated_cost_saved": round(estimated_cost_saved, 6),
            "cache_hits": self.stats["hits"]
        }
    
    def get_cache_info(self) -> Dict:
        """Get detailed cache information"""
        return {
            "stats": self.get_stats(),
            "token_savings": self.estimate_token_savings(),
            "ttl_hours": self.ttl.total_seconds() / 3600,
            "total_entries": len(self.cache)
        }
    
    def list_cached_entries(self) -> list:
        """List all cached entries (for debugging)"""
        entries = []
        for key, value in self.cache.items():
            entries.append({
                "key": key[:16] + "...",
                "model": value.get("model"),
                "prompt_preview": value.get("prompt", "")[:50] + "...",
                "timestamp": value.get("timestamp"),
                "is_expired": self._is_expired(value.get("timestamp", ""))
            })
        return entries


# Example usage
if __name__ == "__main__":
    # Create cache manager with 1 hour TTL
    cache = CacheManager(ttl_hours=1)
    
    # Test caching
    test_prompt = "What is Python?"
    test_model = "gpt-3.5-turbo"
    test_response = {"answer": "Python is a programming language."}
    
    # First call - cache miss
    print("First call (should be cache miss):")
    result = cache.get(test_prompt, test_model)
    print(f"  Result: {result}")
    
    # Store in cache
    cache.set(test_prompt, test_model, test_response)
    print("  Stored in cache")
    
    # Second call - cache hit
    print("\nSecond call (should be cache hit):")
    result = cache.get(test_prompt, test_model)
    print(f"  Result: {result}")
    
    # Get statistics
    print("\nCache Statistics:")
    print(json.dumps(cache.get_stats(), indent=2))
    
    print("\nToken Savings Estimate:")
    print(json.dumps(cache.estimate_token_savings(), indent=2))
    
    print("\nCache Info:")
    print(json.dumps(cache.get_cache_info(), indent=2))
