from strands import Agent, tool
from agent import build_model, SYSTEM
from tools import get_service_health, get_recent_deploys, search_runbooks

@tool
def runbook_specialist(question: str) -> str:
    """Find and summarise runbook steps for an incident symptom. Cites the runbook file.

    Args:
        question: The symptom or failure to look up.
    """
    a = Agent(model=build_model(), tools=[search_runbooks], callback_handler=None,
              system_prompt="Search the runbooks and return the best match's steps verbatim, with the file name.")
    return str(a(question))

@tool
def comms_specialist(incident_summary: str) -> str:
    """Draft a customer-facing status page update from an internal incident summary.

    Args:
        incident_summary: Internal summary of impact and current actions.
    """
    a = Agent(model=build_model(), callback_handler=None,
              system_prompt="Write a status update: plain language, no internal service names, no blame, "
                            "state impact, current action and when the next update comes. Never mention a possible or unconfirmed cause, including a recent release.")
    return str(a(incident_summary))

triage = Agent(model=build_model(),
               system_prompt=SYSTEM + "\nDelegate runbook lookups and status updates to the specialists. Include the status update word for word.",
               tools=[get_service_health, get_recent_deploys, runbook_specialist, comms_specialist])
result = triage("Checkout is degraded. Triage it and draft a status page update.")
print("\n\nTriage agent usage:", result.metrics.accumulated_usage)
