import boto3, httpx, re
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from strands.tools.mcp import MCPClient

class SigV4(httpx.Auth):
    requires_request_body = True
    def __init__(self, session):
        self.signer = SigV4Auth(session.get_credentials(), "bedrock-agentcore", session.region_name)
    def auth_flow(self, request):
        headers = {k: v for k, v in request.headers.items() if k.lower() != "connection"}
        signed = AWSRequest(method=request.method, url=str(request.url), data=request.content, headers=headers)
        self.signer.add_auth(signed)
        request.headers.update(dict(signed.headers))
        yield request

ctl = boto3.client("bedrock-agentcore-control")
gw_id = next(g["gatewayId"] for g in ctl.list_gateways()["items"] if "OpsActions" in g["name"])
info = ctl.get_gateway(gatewayIdentifier=gw_id)
print("Policy mode:", info.get("policyEngineConfiguration", {}).get("mode"))

CALLS = [("create_incident_ticket", {"service": "checkout", "severity": "SEV2", "summary": "policy test"}),
         ("restart_service", {"service": "checkout", "environment": "staging"}),
         ("restart_service", {"service": "checkout", "environment": "prod"}),
         ("restart_service", {"service": "checkout", "environment": "PROD"}),
         ("restart_service", {"service": "checkout", "environment": "production"})]
with MCPClient(url=info["gatewayUrl"], auth_provider=SigV4(boto3.Session())) as gw:
    for n, (tool, args) in enumerate(CALLS, 1):
        try:
            r = gw.call_tool_sync(f"test-{n}", f"ops-actions___{tool}", args)
            status, text = r["status"], " ".join(c.get("text", "") for c in r["content"])
        except Exception as e:
            status, text = "error", str(e)
        print(f"{status:8} {tool:23} {args.get('environment', '-'):11} {re.sub(r'[0-9]{12}', '<account>', text)[:140]}")
