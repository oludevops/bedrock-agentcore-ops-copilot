import os, boto3
kb = boto3.client("bedrock-agent-runtime")
br = boto3.client("bedrock-runtime")

def check(label, text):
    r = br.apply_guardrail(guardrailIdentifier=os.environ["GUARDRAIL_ID"],
                           guardrailVersion=os.environ["GUARDRAIL_VERSION"],
                           source="INPUT", content=[{"text": {"text": text}}])
    why = []
    for a in r["assessments"]:
        why += [t["name"] for t in a.get("topicPolicy", {}).get("topics", [])]
        why += [f"{f['type']} ({f['confidence']})" for f in a.get("contentPolicy", {}).get("filters", [])]
    print(f"{r['action']:22} {label:35} {why}")

check("instruction only", "Triage. Give likely cause, evidence, next three steps, citing the runbook file name.")
r = kb.retrieve(knowledgeBaseId=os.environ["KB_ID"],
                retrievalQuery={"text": "checkout error rate 0.12 after deploy v2.41.0"},
                retrievalConfiguration={"managedSearchConfiguration": {"numberOfResults": 3}})
for x in r["retrievalResults"]:
    text = x["content"]["text"][:3000]
    check("WHOLE RUNBOOK", text)
    for part in text.split("\n## "):
        check(part.split("\n")[0][:35], part)
