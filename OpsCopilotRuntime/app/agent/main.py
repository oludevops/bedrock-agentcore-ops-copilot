import os
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig, RetrievalConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager
from agent import build_agent

MEMORY_ID = os.environ.get("MEMORY_OPSCOPILOTMEMORY_ID")   # set on deploy
app = BedrockAgentCoreApp()

def memory_for(actor_id, session_id):
    if not MEMORY_ID:
        return None                                         # local dev: run without memory
    cfg = AgentCoreMemoryConfig(
        memory_id=MEMORY_ID, actor_id=actor_id, session_id=session_id,
        retrieval_config={
            "/users/{actorId}/preferences": RetrievalConfig(top_k=3, relevance_score=0.3),
            "/users/{actorId}/facts": RetrievalConfig(top_k=5, relevance_score=0.3)})
    return AgentCoreMemorySessionManager(cfg, region_name=os.environ.get("AWS_REGION"))

@app.entrypoint
def invoke(payload, context):
    user = payload.get("user", "anonymous")
    agent = build_agent(session_manager=memory_for(user, context.session_id))
    result = agent(payload.get("prompt", ""))
    return {"result": str(result), "user": user, "session": context.session_id, "memory": bool(MEMORY_ID)}

if __name__ == "__main__":
    app.run()
