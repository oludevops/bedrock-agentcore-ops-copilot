import boto3, json, os, uuid
from botocore.config import Config

arn = os.environ["RUNTIME_ARN"]
c = boto3.client("bedrock-agentcore", config=Config(read_timeout=300, retries={"total_max_attempts": 1}))
sid = f"incident-{uuid.uuid4()}"          # must be at least 33 characters
try:
    r = c.invoke_agent_runtime(agentRuntimeArn=arn, runtimeSessionId=sid,
            payload=json.dumps({"prompt": "Checkout is throwing 5xx. Triage it."}).encode())
    body = json.loads(r["response"].read())
    print(body["result"])
    print("\nsession:", body["session"])
finally:
    c.stop_runtime_session(agentRuntimeArn=arn, runtimeSessionId=sid)
    print("session stopped")
