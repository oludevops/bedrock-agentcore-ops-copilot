import boto3, json, os, time, uuid
from botocore.config import Config

arn = os.environ["RUNTIME_ARN"]
rt = boto3.client("bedrock-agentcore", config=Config(read_timeout=300, retries={"total_max_attempts": 1}))
ctl = boto3.client("bedrock-agentcore-control")
mem = next(m["id"] for m in ctl.list_memories()["memories"] if "OpsCopilotMemory" in m["id"])

def ask(user, prompt):
    sid = f"incident-{uuid.uuid4()}"
    try:
        r = rt.invoke_agent_runtime(agentRuntimeArn=arn, runtimeSessionId=sid,
                payload=json.dumps({"user": user, "prompt": prompt}).encode())
        body = json.loads(r["response"].read())
        words = len(body["result"].split())
        print(f"\n===== {user} | memory={body['memory']} | {words} words =====\n{body['result']}", flush=True)
    finally:
        rt.stop_runtime_session(agentRuntimeArn=arn, runtimeSessionId=sid)

def records(user, kind):
    out = rt.list_memory_records(memoryId=mem, namespace=f"/users/{user}/{kind}")
    return [x["content"]["text"] for x in out["memoryRecordSummaries"]]

ask("olu", "I'm on-call for checkout this week. Always give me read-only kubectl commands "
           "and keep answers under 150 words.")

start = time.time()
while not records("olu", "preferences") and time.time() - start < 300:
    print("...waiting for memory to extract the preference...", flush=True)
    time.sleep(20)
print(f"waited {time.time() - start:.0f} s")

ask("olu", "Checkout is throwing 5xx. Triage it.")      # same user, new session
ask("sam", "Checkout is throwing 5xx. Triage it.")      # different user

for user in ["olu", "sam"]:
    for kind in ["preferences", "facts"]:
        found = records(user, kind)
        print(f"\n/users/{user}/{kind}: {len(found)} record(s)")
        for text in found:
            print("  -", text[:200])
