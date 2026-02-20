"""
Token Usage Tracker
Tracks token usage across API calls
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class TokenUsage:
    """Represents a single token usage record"""
    
    def __init__(self, prompt_tokens: int, completion_tokens: int, model: str, timestamp: Optional[str] = None):
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.total_tokens = prompt_tokens + completion_tokens
        self.model = model
        self.timestamp = timestamp or datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "model": self.model,
            "timestamp": self.timestamp
        }


class TokenTracker:
    """Tracks and manages token usage"""
    
    def __init__(self, storage_path: str = "token_usage.json"):
        self.storage_path = Path(storage_path)
        self.usage_records: List[TokenUsage] = []
        self.load_usage()
    
    def load_usage(self):
        """Load usage records from storage"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    for record in data:
                        usage = TokenUsage(
                            prompt_tokens=record['prompt_tokens'],
                            completion_tokens=record['completion_tokens'],
                            model=record['model'],
                            timestamp=record['timestamp']
                        )
                        self.usage_records.append(usage)
            except Exception as e:
                print(f"Error loading usage data: {e}")
    
    def save_usage(self):
        """Save usage records to storage"""
        try:
            with open(self.storage_path, 'w') as f:
                data = [record.to_dict() for record in self.usage_records]
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving usage data: {e}")
    
    def add_usage(self, prompt_tokens: int, completion_tokens: int, model: str):
        """Add a new usage record"""
        usage = TokenUsage(prompt_tokens, completion_tokens, model)
        self.usage_records.append(usage)
        self.save_usage()
        return usage
    
    def get_total_usage(self) -> Dict:
        """Get total token usage statistics"""
        total_prompt = sum(r.prompt_tokens for r in self.usage_records)
        total_completion = sum(r.completion_tokens for r in self.usage_records)
        total = total_prompt + total_completion
        
        return {
            "total_prompt_tokens": total_prompt,
            "total_completion_tokens": total_completion,
            "total_tokens": total,
            "total_requests": len(self.usage_records)
        }
    
    def get_usage_by_model(self) -> Dict[str, Dict]:
        """Get usage breakdown by model"""
        model_usage = {}
        
        for record in self.usage_records:
            if record.model not in model_usage:
                model_usage[record.model] = {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0,
                    "requests": 0
                }
            
            model_usage[record.model]["prompt_tokens"] += record.prompt_tokens
            model_usage[record.model]["completion_tokens"] += record.completion_tokens
            model_usage[record.model]["total_tokens"] += record.total_tokens
            model_usage[record.model]["requests"] += 1
        
        return model_usage
    
    def get_recent_usage(self, limit: int = 10) -> List[Dict]:
        """Get recent usage records"""
        recent = self.usage_records[-limit:] if self.usage_records else []
        return [record.to_dict() for record in reversed(recent)]
    
    def reset_usage(self):
        """Reset all usage records"""
        self.usage_records = []
        self.save_usage()


# Example usage
if __name__ == "__main__":
    tracker = TokenTracker()
    
    # Add some sample usage
    tracker.add_usage(100, 50, "gpt-3.5-turbo")
    tracker.add_usage(200, 100, "gpt-4")
    tracker.add_usage(150, 75, "gpt-3.5-turbo")
    
    print("Total Usage:")
    print(tracker.get_total_usage())
    
    print("\nUsage by Model:")
    print(tracker.get_usage_by_model())
    
    print("\nRecent Usage:")
    print(tracker.get_recent_usage())
