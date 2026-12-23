import os, boto3
from strands import tool

FAKE_HEALTH = {"checkout": {"error_rate": 0.12, "p95_ms": 2300},
               "search": {"error_rate": 0.001, "p95_ms": 180},
               "payments": {"error_rate": 0.004, "p95_ms": 950}}
FAKE_DEPLOYS = {"checkout": [{"version": "v2.41.0", "minutes_ago": 22, "author": "ci-bot"}]}
_kb = boto3.client("bedrock-agent-runtime")

@tool
def get_service_health(service: str) -> dict:
    """Return the current error rate (0-1) and p95 latency in ms for a service.

    Args:
        service: Service name, for example checkout, search or payments.
    """
    return FAKE_HEALTH.get(service, {"error": f"unknown service {service}"})

@tool
def get_recent_deploys(service: str) -> list:
    """List deployments to a service in the last two hours, newest first.

    Args:
        service: Service name.
    """
    return FAKE_DEPLOYS.get(service, [])

@tool
def search_runbooks(query: str) -> list:
    """Search the team's incident runbooks. Use it to find diagnosis and mitigation steps.

    Args:
        query: A short description of the symptom, for example "checkout 5xx after deploy".
    """
    r = _kb.retrieve(knowledgeBaseId=os.environ["KB_ID"], retrievalQuery={"text": query},
                     retrievalConfiguration={"managedSearchConfiguration": {"numberOfResults": 3}})
    return [{"file": x.get("location", {}).get("s3Location", {}).get("uri", "?").split("/")[-1],
             "score": round(x.get("score", 0), 3),
             "text": x["content"]["text"][:1500]}
            for x in r["retrievalResults"]]
