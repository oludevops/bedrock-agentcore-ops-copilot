import os, boto3
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_aws import ChatBedrockConverse
from tools import FAKE_HEALTH, FAKE_DEPLOYS

llm = ChatBedrockConverse(model=os.environ["MODEL_ID"],
                          guardrails={"guardrailIdentifier": os.environ["GUARDRAIL_ID"],
                                      "guardrailVersion": os.environ["GUARDRAIL_VERSION"],
                                      "trace": "enabled"})
kb = boto3.client("bedrock-agent-runtime")

def ask(prompt, reference=""):
    # Only guard_content is checked on the way in; the answer is always checked.
    parts = [{"type": "guard_content", "text": prompt}]
    if reference:
        parts.append({"type": "text", "text": reference})
    c = llm.invoke([("human", parts)]).content
    return c if isinstance(c, str) else "".join(b.get("text", "") for b in c if isinstance(b, dict))

class S(TypedDict, total=False):
    service: str; health: dict; deploys: list; runbook: str; status_update: str; answer: str

def gather(s):
    return {"health": FAKE_HEALTH[s["service"]], "deploys": FAKE_DEPLOYS.get(s["service"], [])}

def runbook(s):
    q = f"{s['service']} error rate {s['health']['error_rate']} after deploy {s['deploys']}"
    r = kb.retrieve(knowledgeBaseId=os.environ["KB_ID"], retrievalQuery={"text": q},
                    retrievalConfiguration={"managedSearchConfiguration": {"numberOfResults": 3}})
    return {"runbook": "\n\n".join(
        f"[{x.get('location', {}).get('s3Location', {}).get('uri', '?').split('/')[-1]}]\n"
        + x["content"]["text"][:3000] for x in r["retrievalResults"])}

def comms(s):
    return {"status_update": ask(
        "Write a 3-sentence customer-facing status page update. Plain language, no internal service names, "
        "no blame, and never mention releases, deploys or a suspected cause: state impact, current action "
        f"and when the next update comes. Facts: the checkout experience is degraded, {s['health']}.")}

def answer(s):
    return {"answer": ask(
        f"Triage. Health {s['health']}. Deploys {s['deploys']}. "
        "Give likely cause, evidence, next three steps, citing the runbook file name.",
        reference=f"Runbook:\n{s['runbook']}")}

def route(s):
    return "comms" if s["health"]["error_rate"] > 0.05 else "answer"

g = StateGraph(S)
for name, fn in [("gather", gather), ("runbook", runbook), ("comms", comms), ("answer", answer)]:
    g.add_node(name, fn)
g.set_entry_point("gather")
g.add_edge("gather", "runbook")
g.add_conditional_edges("runbook", route, {"comms": "comms", "answer": "answer"})
g.add_edge("comms", "answer")
g.add_edge("answer", END)
app = g.compile()

print(app.get_graph().draw_mermaid())
result = app.invoke({"service": "checkout"})
print("=== STATUS UPDATE ===\n", result.get("status_update", "(none: below the 5% threshold)"))
print("\n=== TRIAGE ===\n", result["answer"])
