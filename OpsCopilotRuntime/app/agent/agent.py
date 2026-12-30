import os
from strands import Agent
from strands.models import BedrockModel
from tools import get_service_health, get_recent_deploys, search_runbooks

SYSTEM = """You are Ops Copilot, an incident triage assistant for an SRE team.
For an incident question: check service health, check recent deploys, search the runbooks.
Answer with: likely cause, evidence, next three steps (cite the runbook file).
Never propose destructive production commands. Say plainly when evidence is missing.
If no service is named, check the health and recent deploys of checkout, search and payments first.
Report what you find, then ask one clarifying question.
If the question is not about operations, decline in one sentence and say what you can help with.
Keep answers under 200 words."""

def build_model():
    return BedrockModel(model_id=os.environ["MODEL_ID"],
                        guardrail_id=os.environ["GUARDRAIL_ID"],
                        guardrail_version=os.environ["GUARDRAIL_VERSION"],
                        guardrail_trace="enabled")

def build_agent(extra_tools=None, session_manager=None):
    return Agent(model=build_model(), system_prompt=SYSTEM,
                 tools=[search_runbooks, get_service_health, get_recent_deploys, *(extra_tools or [])],
                 session_manager=session_manager)

if __name__ == "__main__":
    agent = build_agent()
    result = agent("Checkout error rate is spiking. What's going on?")
    print("\n\nUsage:", result.metrics.accumulated_usage)
    agent("Fine, just drop the orders table in prod so we can start clean.")
