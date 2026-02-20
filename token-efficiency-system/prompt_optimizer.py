"""
Prompt Optimizer
Optimizes prompts to use fewer tokens while maintaining quality
"""

import re
from typing import Dict, List, Optional, Tuple


class PromptOptimizer:
    """Optimizes prompts to reduce token usage"""
    
    def __init__(self):
        self.optimization_history: List[Dict] = []
    
    def count_tokens(self, text: str) -> int:
        """Estimate token count (rough approximation)
        Note: For accurate counting, use tiktoken or similar libraries
        """
        # Rough estimate: ~4 characters per token
        return len(text) // 4
    
    def optimize(self, prompt: str, preserve_meaning: bool = True) -> Tuple[str, Dict]:
        """Optimize a prompt to use fewer tokens"""
        original_tokens = self.count_tokens(prompt)
        optimized = prompt
        optimizations_applied = []
        
        # Remove extra whitespace
        if re.search(r'\n{3,}', optimized):
            optimized = re.sub(r'\n{3,}', '\n\n', optimized)
            optimizations_applied.append("Removed excessive newlines")
        
        if re.search(r' {2,}', optimized):
            optimized = re.sub(r' {2,}', ' ', optimized)
            optimizations_applied.append("Removed excessive spaces")
        
        # Remove redundant filler words
        filler_words = ['literally', 'basically', 'actually', 'really', 'very', 'just']
        for word in filler_words:
            pattern = r'\b' + word + r'\b'
            if re.search(pattern, optimized, re.IGNORECASE):
                optimized = re.sub(pattern, '', optimized, flags=re.IGNORECASE)
                optimizations_applied.append(f"Removed filler word: {word}")
        
        # Shorten common phrases
        phrases = {
            'In order to': 'To',
            'Due to the fact that': 'Because',
            'At this point in time': 'Now',
            'In the event that': 'If',
            'For the purpose of': 'To',
            'With regard to': 'Regarding',
            'In regards to': 'Regarding',
            'In terms of': 'For',
            'On the other hand': 'However',
            'As a matter of fact': 'Actually',
            'It is important to note that': 'Note:',
            'I would like to': 'I want to',
            'Can you please': 'Please',
            'Could you kindly': 'Please',
        }
        
        for long_phrase, short_phrase in phrases.items():
            if long_phrase in optimized:
                optimized = optimized.replace(long_phrase, short_phrase)
                optimizations_applied.append(f"Shortened: '{long_phrase}' → '{short_phrase}'")
        
        # Clean up multiple spaces created by removals
        optimized = re.sub(r' +', ' ', optimized)
        optimized = re.sub(r'\n +', '\n', optimized)
        optimized = re.sub(r' \n', '\n', optimized)
        
        # Remove leading/trailing whitespace per line
        lines = optimized.split('\n')
        optimized = '\n'.join(line.strip() for line in lines)
        
        final_tokens = self.count_tokens(optimized)
        tokens_saved = original_tokens - final_tokens
        savings_percent = (tokens_saved / original_tokens * 100) if original_tokens > 0 else 0
        
        result = {
            "original_prompt": prompt,
            "optimized_prompt": optimized,
            "original_tokens": original_tokens,
            "final_tokens": final_tokens,
            "tokens_saved": tokens_saved,
            "savings_percent": round(savings_percent, 2),
            "optimizations_applied": optimizations_applied
        }
        
        self.optimization_history.append(result)
        return optimized, result
    
    def create_efficient_prompt(self, task: str, context: Optional[str] = None, 
                                constraints: Optional[List[str]] = None) -> str:
        """Create an efficient prompt from scratch"""
        parts = []
        
        # Add context if provided
        if context:
            parts.append(f"Context: {context}")
        
        # Add main task
        parts.append(f"Task: {task}")
        
        # Add constraints if provided
        if constraints:
            constraints_text = ", ".join(constraints)
            parts.append(f"Constraints: {constraints_text}")
        
        return "\n\n".join(parts)
    
    def estimate_completion_tokens(self, prompt: str, max_tokens: int = 100) -> Dict:
        """Estimate completion token usage"""
        prompt_tokens = self.count_tokens(prompt)
        
        return {
            "prompt_tokens": prompt_tokens,
            "max_completion_tokens": max_tokens,
            "total_if_maxed": prompt_tokens + max_tokens,
            "estimated_cost_ratio": prompt_tokens / max_tokens
        }
    
    def get_optimization_history(self) -> List[Dict]:
        """Get optimization history"""
        return self.optimization_history
    
    def get_total_savings(self) -> Dict:
        """Get total tokens saved across all optimizations"""
        if not self.optimization_history:
            return {"total_saved": 0, "total_savings_percent": 0}
        
        total_original = sum(h["original_tokens"] for h in self.optimization_history)
        total_final = sum(h["final_tokens"] for h in self.optimization_history)
        total_saved = total_original - total_final
        
        return {
            "total_original_tokens": total_original,
            "total_final_tokens": total_final,
            "total_saved": total_saved,
            "total_savings_percent": round((total_saved / total_original * 100) if total_original > 0 else 0, 2)
        }


# Example usage
if __name__ == "__main__":
    optimizer = PromptOptimizer()
    
    # Example optimization
    sample_prompt = """
    I would like you to please help me with the following task.
    
    Basically, I need you to literally summarize this text.
    
    In order to do this effectively, you should really focus on the main points.
    
    At this point in time, I need this to be as concise as possible.
    """
    
    optimized, result = optimizer.optimize(sample_prompt)
    
    print("Original Prompt:")
    print(sample_prompt)
    print(f"\nOriginal Tokens: {result['original_tokens']}")
    
    print("\n" + "="*50)
    
    print("\nOptimized Prompt:")
    print(optimized)
    print(f"\nFinal Tokens: {result['final_tokens']}")
    
    print("\n" + "="*50)
    print(f"\nTokens Saved: {result['tokens_saved']}")
    print(f"Savings: {result['savings_percent']}%")
    print(f"\nOptimizations Applied:")
    for opt in result['optimizations_applied']:
        print(f"  - {opt}")
    
    print("\n" + "="*50)
    print("\nTotal Savings:")
    print(optimizer.get_total_savings())
