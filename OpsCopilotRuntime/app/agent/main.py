from bedrock_agentcore.runtime import BedrockAgentCoreApp
from agent import build_agent

app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload, context):
    agent = build_agent()
    result = agent(payload.get("prompt", ""))
    return {"result": str(result), "session": context.session_id}

if __name__ == "__main__":
    app.run()
