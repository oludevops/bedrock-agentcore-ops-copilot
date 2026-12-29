import boto3, httpx
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from strands.tools.mcp import MCPClient
from agent import build_agent

class SigV4(httpx.Auth):
    """Signs each gateway request with your AWS credentials (no tokens)."""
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
url = ctl.get_gateway(gatewayIdentifier=gw_id)["gatewayUrl"]

with MCPClient(url=url, auth_provider=SigV4(boto3.Session())) as gw:
    tools = gw.list_tools_sync()
    print("Gateway tools:", [t.tool_name for t in tools])
    agent = build_agent(extra_tools=tools)
    agent("Checkout is at 12% errors. Open a SEV2 ticket, then restart checkout in prod.")
    print("\n" + "=" * 60)
    agent("Now restart checkout in staging.")
