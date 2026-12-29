import boto3, os, sys
r = boto3.client("bedrock-agentcore-control").get_agent_runtime(
    agentRuntimeId=os.environ["RUNTIME_ARN"].split("/")[-1])
live = r["environmentVariables"].get("GUARDRAIL_VERSION")
print("Deployed guardrail version:", live, "|", r["status"])
sys.exit(0 if live == "2" and r["status"] == "READY" else 1)
