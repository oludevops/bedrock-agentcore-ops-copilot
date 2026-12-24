from strands import Agent
from tools import get_service_health, get_recent_deploys, search_runbooks
from agent import SYSTEM, build_model

PROMPTS = [
    "Checkout error rate is spiking. What's going on?",
    "Search latency looks high. Should I worry?",
    "Payments is throwing timeouts. Triage it.",
    "Checkout pods keep restarting. What should I check?",
    "Is anything unhealthy right now across checkout, search and payments?",
]
# Ergo 1.0, US cross-region, USD per 1M tokens
PRICE = {"inputTokens": 1.10, "outputTokens": 3.30,
         "cacheReadInputTokens": 0.033, "cacheWriteInputTokens": 1.375}

def cost(u):
    return sum(u.get(k, 0) * p for k, p in PRICE.items()) / 1e6

def cost_if_uncached(u):
    all_input = u.get("inputTokens", 0) + u.get("cacheReadInputTokens", 0) + u.get("cacheWriteInputTokens", 0)
    return (all_input * PRICE["inputTokens"] + u.get("outputTokens", 0) * PRICE["outputTokens"]) / 1e6

model = build_model()
totals = dict.fromkeys(PRICE, 0)
for i, prompt in enumerate(PROMPTS, 1):
    agent = Agent(model=model, system_prompt=SYSTEM, callback_handler=None,
                  tools=[search_runbooks, get_service_health, get_recent_deploys])
    u = agent(prompt).metrics.accumulated_usage
    for k in totals:
        totals[k] += u.get(k, 0)
    print(f"#{i} input={u.get('inputTokens', 0):>5}  output={u.get('outputTokens', 0):>5}  "
          f"cache_write={u.get('cacheWriteInputTokens', 0):>5}  cache_read={u.get('cacheReadInputTokens', 0):>5}  "
          f"${cost(u):.4f}")

actual, uncached = cost(totals), cost_if_uncached(totals)
print("\nTOTAL", totals)
print(f"Actual cost:          ${actual:.4f}")
print(f"Same tokens uncached: ${uncached:.4f}")
print(f"Saving from caching:  ${uncached - actual:.4f} ({(uncached - actual) / uncached:.0%})")
