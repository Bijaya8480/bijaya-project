# Token Efficiency System

A comprehensive system to manage and optimize API tokens for Large Language Model (LLM) services. This system helps developers reduce API costs, optimize prompt efficiency, and cache responses for better performance.

## 📖 Project Overview

The **Token Efficiency System** is designed to help developers and organizations maximize the efficiency of their LLM API usage. It provides tools for tracking token usage, optimizing prompts, calculating costs, managing API keys, and caching responses to minimize redundant API calls.

## 📝 Project Summary

The **Token Efficiency System** is a comprehensive Python-based tool that helps developers optimize their LLM (Large Language Model) API usage and reduce costs. This system addresses the growing need for efficient API resource management as LLM usage becomes more prevalent in applications.

**Key Highlights:**
- **Cost Reduction**: Automatically optimizes prompts to use fewer tokens, reducing API costs by up to 30%
- **Smart Caching**: Caches API responses to avoid redundant calls, significantly improving response times and saving tokens
- **Multi-Provider Support**: Works with major LLM providers including OpenAI (GPT-3.5, GPT-4) and Anthropic (Claude)
- **Usage Tracking**: Provides detailed insights into token consumption across different models and time periods
- **Cost Analytics**: Calculates and tracks API spending with comprehensive cost reports

**Benefits:**
- Reduce LLM API costs through prompt optimization and intelligent caching
- Gain visibility into token usage patterns and spending
- Improve application performance with cached responses
- Simplify API key management across multiple providers

## 🚀 Features

### 1. Token Tracking
- Track prompt and completion tokens for each API request
- Monitor usage across multiple models (GPT-3.5, GPT-4, Claude, etc.)
- Generate comprehensive usage reports

### 2. Prompt Optimization
- Automatically optimize prompts to use fewer tokens
- Remove redundant words and phrases
- Improve prompt efficiency without losing meaning
- Report token savings percentage
- **Detailed Analysis**: Get comprehensive optimization reports including:
  - Original vs optimized token count comparison
  - Estimated cost savings per request
  - Projected daily and monthly savings based on request volume
  - List of specific optimizations applied (e.g., removed polite phrases,精简冗余内容)
  - Personalized recommendations for further improvement

### 3. Cost Calculation
- Calculate API costs based on token usage
- Support for multiple LLM providers (OpenAI, Anthropic)
- Track total spending across all models
- Generate cost reports

### 4. API Key Management
- Secure storage and management of API keys
- Support for multiple providers:
  - OpenAI (GPT-3.5, GPT-4, etc.)
  - Anthropic (Claude, etc.)
- Easy key rotation and management

### 5. Response Caching
- Cache API responses to avoid redundant calls
- Configurable TTL (Time To Live) for cached data
- Track cache hit/miss rates
- Estimate token and cost savings from caching

## 📁 Project Directory Structure

```
token-efficiency-system/
├── main.py                    # Main entry point with TokenEfficiencySystem class
├── token_tracker.py           # Track and manage token usage
├── prompt_optimizer.py        # Optimize prompts for efficiency
├── api_key_manager.py         # Manage API keys for providers
├── cost_calculator.py         # Calculate API costs
├── cache_manager.py           # Cache responses to save tokens
├── requirements.txt           # Python dependencies
├── token_usage.json           # Token usage data storage
├── cost_data.json             # Cost data storage
├── LICENSE                    # MIT License
├── README.md                  # Project documentation
└── cache/
    └── cache_data.json        # Cached response data
```

## 🛠️ Installation

1. Clone or download the project:

```
bash
git clone <repository-url>
cd token-efficiency-system
```

2. Install dependencies (if any):

```
bash
pip install -r requirements.txt
```

3. Configure your API keys in `api_key_manager.py` or via environment variables.

## 💻 Usage

### Quick Start

Run the default prompt optimizer:

```
bash
python main.py
```

### Demo Mode

Run in demo mode to see all features in action:

```
bash
python main.py --demo
```

### Interactive Mode

Run in interactive mode for more control:

```
bash
python main.py --interactive
```

**Interactive Mode Commands:**
- `1` - Track usage (enter prompt tokens, completion tokens, and model)
- `2` - Optimize prompt (with detailed analysis)
- `3` - Calculate cost
- `4` - Check cache (enter prompt and model to check if cached)
- `5` - Get full report
- `6` - Quick prompt optimizer (single prompt input)
- `0` - Exit

### Programmatic Usage

```
python
from main import TokenEfficiencySystem

# Initialize the system
system = TokenEfficiencySystem()

# Track token usage
system.track_usage(prompt_tokens=100, completion_tokens=50, model="gpt-3.5-turbo")

# Optimize a prompt
optimized_prompt = system.optimize_prompt("Your long prompt here...")

# Calculate cost
cost = system.calculate_cost(prompt_tokens=100, completion_tokens=50, model="gpt-3.5-turbo")

# Check cache
cached_response = system.get_cached_response("Your prompt", "gpt-3.5-turbo")

# Cache a response
system.cache_response("Your prompt", "gpt-3.5-turbo", {"answer": "..."})

# Get full report
system.get_full_report()
```

## 📊 Sample Output

```
============================================================
TOKEN EFFICIENCY SYSTEM REPORT
============================================================

📊 TOKEN USAGE:
  Total Tokens: 150
  Total Requests: 1

💰 COST SUMMARY:
  Total Cost: $0.002250

📝 PROMPT OPTIMIZATION:
  Total Tokens Saved: 45
  Savings: 30%

⚡ CACHE PERFORMANCE:
  Cache Hits: 1
  Cache Misses: 0
  Hit Rate: 100%
  Estimated Tokens Saved: 150
  Estimated Cost Saved: $0.002250

============================================================
```

## 🔧 Configuration

### API Providers

The system supports multiple LLM providers. Configure in `api_key_manager.py`:

- **OpenAI**: GPT-3.5, GPT-4, GPT-4 Turbo
- **Anthropic**: Claude, Claude Instant

### Cache Settings

Configure cache TTL (in hours) when initializing:

```
python
cache_manager = CacheManager(ttl_hours=24)  # Default: 24 hours
```




