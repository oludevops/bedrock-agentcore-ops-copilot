import boto3, json, os, uuid
from botocore.config import Config
arn = os.environ["RUNTIME_ARN"]
rt = boto3.client("bedrock-agentcore", config=Config(read_timeout=300, retries={"total_max_attempts": 1}))
ctl = boto3.client("bedrock-agentcore-control")
mem = next(m["id"] for m in ctl.list_memories()["memories"] if "OpsCopilotMemory" in m["id"])
sid = f"incident-{uuid.uuid4()}"
try:
    r = rt.invoke_agent_runtime(agentRuntimeArn=arn, runtimeSessionId=sid,
            payload=json.dumps({"user": "sam", "prompt": "Checkout is throwing 5xx. Triage it."}).encode())
    text = json.loads(r["response"].read())["result"]
    print(f"\n===== sam | {len(text.split())} words =====\n{text}")
finally:
    rt.stop_runtime_session(agentRuntimeArn=arn, runtimeSessionId=sid)
for user in ["olu", "sam"]:
    for kind in ["preferences", "facts"]:
        recs = rt.list_memory_records(memoryId=mem, namespace=f"/users/{user}/{kind}")["memoryRecordSummaries"]
        print(f"\n/users/{user}/{kind}: {len(recs)} record(s)")
        for x in recs:
            print("  -", x["content"]["text"][:200])
