import time

def lambda_handler(event, context):
    # The gateway passes the tool name as "<target>___<tool>"
    tool = context.client_context.custom["bedrockAgentCoreToolName"].split("___")[-1]
    if tool == "create_incident_ticket":
        return {"ticket_id": f"INC-{int(time.time())}", "status": "open", **event}
    if tool == "restart_service":
        return {"restarted": event["service"], "environment": event["environment"], "result": "ok (mock)"}
    return {"error": f"unknown tool {tool}"}
