import boto3, os

br = boto3.client("bedrock-runtime")
MODEL = os.environ["MODEL_ID"]

def get_service_health(service: str) -> dict:
    fake = {"checkout": {"error_rate": 0.12, "p95_ms": 2300},
            "search": {"error_rate": 0.001, "p95_ms": 180}}
    return fake.get(service, {"error": f"unknown service {service}"})

tool_config = {"tools": [{"toolSpec": {
    "name": "get_service_health",
    "description": "Current error rate and p95 latency for a service",
    "inputSchema": {"json": {"type": "object",
        "properties": {"service": {"type": "string"}},
        "required": ["service"]}}}}]}

messages = [{"role": "user", "content": [{"text": "Is checkout healthy? Compare it with search."}]}]

print("MODEL:", MODEL)
while True:
    resp = br.converse(modelId=MODEL, messages=messages, toolConfig=tool_config)
    msg = resp["output"]["message"]
    messages.append(msg)
    print("stopReason:", resp["stopReason"], "| usage:", resp["usage"])
    if resp["stopReason"] != "tool_use":
        print(next(b["text"] for b in msg["content"] if "text" in b))
        break
    results = []
    for block in msg["content"]:
        if "toolUse" in block:
            tu = block["toolUse"]
            print("  -> calling", tu["name"], tu["input"])
            results.append({"toolResult": {"toolUseId": tu["toolUseId"],
                            "content": [{"json": get_service_health(**tu["input"])}]}})
    messages.append({"role": "user", "content": results})
