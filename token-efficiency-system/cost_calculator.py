"""
Cost Calculator
Calculates and tracks costs based on token usage
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional


class CostCalculator:
    """Calculates costs for LLM API usage"""
    
    # Default pricing (can be customized)
    DEFAULT_PRICING = {
        "gpt-4": {"prompt": 0.03, "completion": 0.06},  # per 1K tokens
        "gpt-4-turbo": {"prompt": 0.01, "completion": 0.03},
        "gpt-3.5-turbo": {"prompt": 0.001, "completion": 0.002},
        "gpt-3.5-turbo-16k": {"prompt": 0.003, "completion": 0.004},
        "claude-3-opus": {"prompt": 0.015, "completion": 0.075},
        "claude-3-sonnet": {"prompt": 0.003, "completion": 0.015},
        "claude-3-haiku": {"prompt": 0.00025, "completion": 0.00125},
    }
    
    def __init__(self, storage_path: str = "cost_data.json", custom_pricing: Optional[Dict] = None):
        self.storage_path = Path(storage_path)
        self.pricing = custom_pricing or self.DEFAULT_PRICING
        self.cost_records: List[Dict] = []
        self.load_costs()
    
    def load_costs(self):
        """Load cost records from storage"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    self.cost_records = json.load(f)
            except Exception as e:
                print(f"Error loading cost data: {e}")
    
    def save_costs(self):
        """Save cost records to storage"""
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.cost_records, f, indent=2)
        except Exception as e:
            print(f"Error saving cost data: {e}")
    
    def calculate_cost(self, prompt_tokens: int, completion_tokens: int, model: str) -> float:
        """Calculate cost for a single API call"""
        model_pricing = self.pricing.get(model, self.pricing["gpt-3.5-turbo"])
        
        prompt_cost = (prompt_tokens / 1000) * model_pricing["prompt"]
        completion_cost = (completion_tokens / 1000) * model_pricing["completion"]
        
        return prompt_cost + completion_cost
    
    def add_cost(self, prompt_tokens: int, completion_tokens: int, model: str, 
                 metadata: Optional[Dict] = None):
        """Add a new cost record"""
        cost = self.calculate_cost(prompt_tokens, completion_tokens, model)
        
        record = {
            "timestamp": datetime.now().isoformat(),
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
            "model": model,
            "cost": cost,
            "metadata": metadata or {}
        }
        
        self.cost_records.append(record)
        self.save_costs()
        return record
    
    def get_total_cost(self) -> Dict:
        """Get total cost across all records"""
        total_cost = sum(r["cost"] for r in self.cost_records)
        total_prompt = sum(r["prompt_tokens"] for r in self.cost_records)
        total_completion = sum(r["completion_tokens"] for r in self.cost_records)
        total_tokens = total_prompt + total_completion
        
        return {
            "total_cost": round(total_cost, 6),
            "total_prompt_tokens": total_prompt,
            "total_completion_tokens": total_completion,
            "total_tokens": total_tokens,
            "total_requests": len(self.cost_records)
        }
    
    def get_cost_by_model(self) -> Dict[str, Dict]:
        """Get cost breakdown by model"""
        model_costs = {}
        
        for record in self.cost_records:
            model = record["model"]
            if model not in model_costs:
                model_costs[model] = {
                    "total_cost": 0,
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0,
                    "requests": 0
                }
            
            model_costs[model]["total_cost"] += record["cost"]
            model_costs[model]["prompt_tokens"] += record["prompt_tokens"]
            model_costs[model]["completion_tokens"] += record["completion_tokens"]
            model_costs[model]["total_tokens"] += record["total_tokens"]
            model_costs[model]["requests"] += 1
        
        # Round costs
        for model in model_costs:
            model_costs[model]["total_cost"] = round(model_costs[model]["total_cost"], 6)
        
        return model_costs
    
    def get_cost_by_date(self, days: int = 7) -> Dict[str, float]:
        """Get cost breakdown by date"""
        cutoff_date = datetime.now() - timedelta(days=days)
        cost_by_date = {}
        
        for record in self.cost_records:
            record_date = datetime.fromisoformat(record["timestamp"])
            if record_date >= cutoff_date:
                date_str = record_date.strftime("%Y-%m-%d")
                if date_str not in cost_by_date:
                    cost_by_date[date_str] = 0
                cost_by_date[date_str] += record["cost"]
        
        # Round costs
        cost_by_date = {k: round(v, 6) for k, v in cost_by_date.items()}
        return cost_by_date
    
    def get_daily_average(self, days: int = 7) -> float:
        """Get daily average cost"""
        cost_by_date = self.get_cost_by_date(days)
        if cost_by_date:
            return round(sum(cost_by_date.values()) / len(cost_by_date), 6)
        return 0.0
    
    def get_monthly_projection(self) -> float:
        """Project monthly cost based on current spending"""
        daily_avg = self.get_daily_average(30)
        return round(daily_avg * 30, 2)
    
    def get_recent_costs(self, limit: int = 10) -> List[Dict]:
        """Get recent cost records"""
        recent = self.cost_records[-limit:] if self.cost_records else []
        return recent
    
    def set_custom_pricing(self, model: str, prompt_price: float, completion_price: float):
        """Set custom pricing for a model"""
        self.pricing[model] = {
            "prompt": prompt_price,
            "completion": completion_price
        }
        print(f"Custom pricing set for {model}: ${prompt_price}/1K prompt, ${completion_price}/1K completion")
    
    def reset_costs(self):
        """Reset all cost records"""
        self.cost_records = []
        self.save_costs()
    
    def export_report(self) -> Dict:
        """Export a comprehensive cost report"""
        return {
            "generated_at": datetime.now().isoformat(),
            "total_costs": self.get_total_cost(),
            "costs_by_model": self.get_cost_by_model(),
            "costs_by_date": self.get_cost_by_date(30),
            "daily_average": self.get_daily_average(30),
            "monthly_projection": self.get_monthly_projection()
        }


# Example usage
if __name__ == "__main__":
    calculator = CostCalculator()
    
    # Add sample cost records
    calculator.add_cost(100, 50, "gpt-3.5-turbo")
    calculator.add_cost(200, 100, "gpt-4")
    calculator.add_cost(150, 75, "gpt-3.5-turbo")
    calculator.add_cost(300, 150, "gpt-4-turbo")
    
    print("Cost Calculator Demo")
    print("="*50)
    
    print("\nTotal Costs:")
    print(calculator.get_total_cost())
    
    print("\nCosts by Model:")
    print(calculator.get_cost_by_model())
    
    print("\nCosts by Date (last 7 days):")
    print(calculator.get_cost_by_date(7))
    
    print("\nDaily Average (last 30 days):")
    print(f"${calculator.get_daily_average(30)}")
    
    print("\nMonthly Projection:")
    print(f"${calculator.get_monthly_projection()}")
    
    print("\nCost Report:")
    print(json.dumps(calculator.export_report(), indent=2))
