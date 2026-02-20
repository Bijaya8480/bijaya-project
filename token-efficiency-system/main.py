"""
Token Efficiency System - Main Entry Point
A comprehensive system to manage and optimize API tokens for LLM services
"""

import os
import sys
from pathlib import Path

# Add the script's directory to the path to handle imports correctly
script_dir = Path(__file__).parent
if str(script_dir) not in sys.path:
    sys.path.insert(0, str(script_dir))

try:
    from token_tracker import TokenTracker
    from prompt_optimizer import PromptOptimizer
    from api_key_manager import APIKeyManager, OpenAIProvider, AnthropicProvider
    from cost_calculator import CostCalculator
    from cache_manager import CacheManager
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Please ensure all required modules are installed.")
    sys.exit(1)


class TokenEfficiencySystem:
    """Main class that integrates all token efficiency components"""
    
    def __init__(self):
        # Initialize all components
        self.token_tracker = TokenTracker()
        self.prompt_optimizer = PromptOptimizer()
        self.api_key_manager = APIKeyManager()
        self.cost_calculator = CostCalculator()
        self.cache_manager = CacheManager(ttl_hours=24)
        
        print("="*60)
        print("Token Efficiency System")
        print("="*60)
        print("System initialized successfully!")
        print()
    
    def track_usage(self, prompt_tokens: int, completion_tokens: int, model: str):
        """Track token usage"""
        try:
            self.token_tracker.add_usage(prompt_tokens, completion_tokens, model)
            print(f"✓ Tracked usage: {prompt_tokens + completion_tokens} tokens ({model})")
        except Exception as e:
            print(f"Error tracking usage: {e}")
    
    def optimize_prompt(self, prompt: str) -> str:
        """Optimize a prompt to use fewer tokens"""
        try:
            optimized, result = self.prompt_optimizer.optimize(prompt)
            print(f"✓ Optimized prompt: {result['tokens_saved']} tokens saved ({result['savings_percent']}%)")
            return optimized, result
        except Exception as e:
            print(f"Error optimizing prompt: {e}")
            return prompt, None
    
    def analyze_optimization(self, prompt: str, optimized: str, result: dict):
        """Analyze optimization results in detail"""
        print("\n" + "="*60)
        print("📊 OPTIMIZATION ANALYSIS")
        print("="*60)
        
        if result is None:
            print("No optimization result available.")
            return
        
        # Original prompt analysis
        print("\n📝 ORIGINAL PROMPT:")
        print("-" * 40)
        print(f"Token count: {result['original_tokens']}")
        print(f"Character count: {len(prompt)}")
        
        # Optimized prompt analysis
        print("\n✅ OPTIMIZED PROMPT:")
        print("-" * 40)
        print(f"Token count: {result['final_tokens']}")
        print(f"Character count: {len(optimized)}")
        
        # Savings analysis
        print("\n💰 SAVINGS ANALYSIS:")
        print("-" * 40)
        print(f"Tokens saved: {result['tokens_saved']}")
        print(f"Savings percentage: {result['savings_percent']}%")
        
        # Estimate cost savings (assuming gpt-3.5-turbo pricing)
        cost_per_1k = 0.001  # prompt tokens
        estimated_savings = (result['tokens_saved'] / 1000) * cost_per_1k
        print(f"Estimated cost savings per request: ${estimated_savings:.6f}")
        
        # If running many requests daily
        daily_requests = 100  #假设
        daily_savings = estimated_savings * daily_requests
        monthly_savings = daily_savings * 30
        print(f"Estimated daily savings ({daily_requests} requests): ${daily_savings:.4f}")
        print(f"Estimated monthly savings: ${monthly_savings:.2f}")
        
        # Optimizations applied
        print("\n🔧 OPTIMIZATIONS APPLIED:")
        print("-" * 40)
        if result['optimizations_applied']:
            for i, opt in enumerate(result['optimizations_applied'], 1):
                print(f"  {i}. {opt}")
        else:
            print("  No optimizations applied - prompt may already be optimal.")
        
        # Recommendations
        print("\n💡 RECOMMENDATIONS:")
        print("-" * 40)
        
        if result['savings_percent'] < 10:
            print("  - Low savings achieved. Consider:")
            print("    * Removing unnecessary context")
            print("    * Using more concise language")
            print("    * Combining multiple prompts into one")
        
        if len(prompt) > 500:
            print("  - Long prompt detected. Consider:")
            print("    * Breaking into smaller prompts")
            print("    * Using few-shot examples sparingly")
        
        if any(word in prompt.lower() for word in ['please', 'kindly', 'could you']):
            print("  - Consider removing polite phrases for higher savings.")
        
        print("\n" + "="*60)
    
    def calculate_cost(self, prompt_tokens: int, completion_tokens: int, model: str):
        """Calculate and track cost"""
        try:
            cost = self.cost_calculator.calculate_cost(prompt_tokens, completion_tokens, model)
            self.cost_calculator.add_cost(prompt_tokens, completion_tokens, model)
            print(f"✓ Cost calculated: ${cost:.6f}")
            return cost
        except Exception as e:
            print(f"Error calculating cost: {e}")
            return 0
    
    def get_cached_response(self, prompt: str, model: str) -> dict:
        """Get cached response if available"""
        try:
            cached = self.cache_manager.get(prompt, model)
            if cached:
                print(f"✓ Cache hit!")
            else:
                print(f"✓ Cache miss - will need to make API call")
            return cached
        except Exception as e:
            print(f"Error checking cache: {e}")
            return None
    
    def cache_response(self, prompt: str, model: str, response: dict):
        """Cache a response"""
        try:
            self.cache_manager.set(prompt, model, response)
            print(f"✓ Response cached")
        except Exception as e:
            print(f"Error caching response: {e}")
    
    def get_full_report(self):
        """Get comprehensive system report"""
        print("\n" + "="*60)
        print("TOKEN EFFICIENCY SYSTEM REPORT")
        print("="*60)
        
        # Token usage
        print("\n📊 TOKEN USAGE:")
        usage = self.token_tracker.get_total_usage()
        print(f"  Total Tokens: {usage['total_tokens']:,}")
        print(f"  Total Requests: {usage['total_requests']}")
        
        # Cost summary
        print("\n💰 COST SUMMARY:")
        costs = self.cost_calculator.get_total_cost()
        print(f"  Total Cost: ${costs['total_cost']:.6f}")
        
        # Prompt optimization
        print("\n📝 PROMPT OPTIMIZATION:")
        savings = self.prompt_optimizer.get_total_savings()
        print(f"  Total Tokens Saved: {savings['total_saved']:,}")
        print(f"  Savings: {savings['total_savings_percent']}%")
        
        # Cache performance
        print("\n⚡ CACHE PERFORMANCE:")
        cache_stats = self.cache_manager.get_stats()
        print(f"  Cache Hits: {cache_stats['hits']}")
        print(f"  Cache Misses: {cache_stats['misses']}")
        print(f"  Hit Rate: {cache_stats['hit_rate']}%")
        
        # Token savings from cache
        cache_savings = self.cache_manager.estimate_token_savings()
        print(f"  Estimated Tokens Saved: {cache_savings['estimated_tokens_saved']:,}")
        print(f"  Estimated Cost Saved: ${cache_savings['estimated_cost_saved']:.6f}")
        
        print("\n" + "="*60)
    
    def run_interactive_mode(self):
        """Run interactive mode"""
        print("\n📌 INTERACTIVE MODE")
        print("Commands:")
        print("  1 - Track usage")
        print("  2 - Optimize prompt (with analysis)")
        print("  3 - Calculate cost")
        print("  4 - Check cache")
        print("  5 - Get full report")
        print("  6 - Add user prompt (quick optimize)")
        print("  0 - Exit")
        print()
        
        while True:
            choice = input("Enter choice: ").strip()
            
            if choice == "0":
                print("Exiting...")
                break
            elif choice == "1":
                try:
                    prompt_tokens = int(input("Enter prompt tokens: "))
                    completion_tokens = int(input("Enter completion tokens: "))
                    model = input("Enter model: ")
                    self.track_usage(prompt_tokens, completion_tokens, model)
                except ValueError:
                    print("Invalid input! Please enter numbers for tokens.")
                except Exception as e:
                    print(f"Error: {e}")
            elif choice == "2":
                print("\nEnter your prompt (press Enter twice to finish):")
                lines = []
                while True:
                    line = input()
                    if line == "":
                        break
                    lines.append(line)
                prompt = "\n".join(lines)
                
                if prompt.strip():
                    optimized, result = self.optimize_prompt(prompt)
                    print("\n" + "-"*40)
                    print("OPTIMIZED PROMPT:")
                    print("-"*40)
                    print(optimized)
                    print()
                    # Show detailed analysis
                    self.analyze_optimization(prompt, optimized, result)
                else:
                    print("No prompt entered.")
            elif choice == "3":
                try:
                    prompt_tokens = int(input("Enter prompt tokens: "))
                    completion_tokens = int(input("Enter completion tokens: "))
                    model = input("Enter model: ")
                    self.calculate_cost(prompt_tokens, completion_tokens, model)
                except ValueError:
                    print("Invalid input! Please enter numbers for tokens.")
                except Exception as e:
                    print(f"Error: {e}")
            elif choice == "4":
                prompt = input("Enter prompt to check: ")
                model = input("Enter model: ")
                self.get_cached_response(prompt, model)
            elif choice == "5":
                self.get_full_report()
            elif choice == "6":
                # Quick user prompt optimization
                print("\n" + "="*60)
                print("🚀 QUICK PROMPT OPTIMIZER")
                print("="*60)
                prompt = input("\nEnter your prompt: ")
                
                if prompt.strip():
                    optimized, result = self.optimize_prompt(prompt)
                    
                    print("\n" + "-"*40)
                    print("ORIGINAL:")
                    print("-"*40)
                    print(prompt)
                    
                    print("\n" + "-"*40)
                    print("OPTIMIZED:")
                    print("-"*40)
                    print(optimized)
                    
                    # Show detailed analysis
                    self.analyze_optimization(prompt, optimized, result)
                else:
                    print("No prompt entered.")
            else:
                print("Invalid choice! Please try again.")
            print()


def main():
    """Main entry point"""
    system = TokenEfficiencySystem()
    
    # Check if running in interactive mode
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        system.run_interactive_mode()
    elif len(sys.argv) > 1 and sys.argv[1] == "--demo":
        # Show quick demo
        print("\n📌 Quick Demo:")
        print()
        
        # Demo: Optimize a prompt - NEW EXAMPLE
        sample_prompt = """
        Please kindly review the following code and provide suggestions
        for improvements. Specifically, I would like you to look at the
        following areas: performance optimization, code readability,
        and best practices. Could you please also give examples?
        """
        
        print("Original prompt:")
        print(sample_prompt)
        
        optimized, result = system.optimize_prompt(sample_prompt)
        
        print("\nOptimized prompt:")
        print(optimized)
        
        # Show detailed analysis
        system.analyze_optimization(sample_prompt, optimized, result)
        
        # Demo: Track usage with different values
        system.track_usage(250, 150, "gpt-4")
        
        # Demo: Calculate cost for GPT-4
        system.calculate_cost(250, 150, "gpt-4")
        
        # Demo: Cache with different prompt
        test_prompt = "Explain neural networks"
        test_response = {"answer": "Neural networks are..."}
        
        cached = system.get_cached_response(test_prompt, "gpt-4")
        system.cache_response(test_prompt, "gpt-4", test_response)
        cached = system.get_cached_response(test_prompt, "gpt-4")
        
        # Show full report
        system.get_full_report()
        
        print("\n✅ Run with --interactive flag for interactive mode")
        print("✅ Run with --demo flag for demo mode")
        print("="*60)
    else:
        # User input mode - ask user for prompt
        print("\n" + "="*60)
        print("🚀 PROMPT OPTIMIZER - Enter your prompt")
        print("="*60)
        print("\nEnter your prompt below (press Enter twice to finish):")
        print("(Or press Enter immediately to see demo)")
        
        lines = []
        while True:
            try:
                line = input()
                if line == "":
                    break
                lines.append(line)
            except EOFError:
                break
        
        if lines:
            prompt = "\n".join(lines)
            print("\n" + "="*60)
            print("OPTIMIZING YOUR PROMPT...")
            print("="*60)
            
            optimized, result = system.optimize_prompt(prompt)
            
            print("\n" + "-"*40)
            print("ORIGINAL PROMPT:")
            print("-"*40)
            print(prompt)
            
            print("\n" + "-"*40)
            print("OPTIMIZED PROMPT:")
            print("-"*40)
            print(optimized)
            
            # Show detailed analysis
            system.analyze_optimization(prompt, optimized, result)
        else:
            # No input, run demo
            print("\nRunning demo...")
            sample_prompt = """
        I would like you to please help me with the following task.
        Basically, I need you to summarize this text.
        In order to do this effectively, you should focus on the main points.
        """
            
            print("Original prompt:")
            print(sample_prompt)
            
            optimized, result = system.optimize_prompt(sample_prompt)
            
            print("\nOptimized prompt:")
            print(optimized)
            
            # Show detailed analysis
            system.analyze_optimization(sample_prompt, optimized, result)
        
        print("\n✅ Run with --interactive flag for interactive mode")
        print("✅ Run with --demo flag for demo mode")
        print("="*60)


if __name__ == "__main__":
    main()
