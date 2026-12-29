import boto3, json, os, re, time
rid = os.environ["RUNTIME_ARN"].split("/")[-1]
logs = boto3.client("logs")
pages = logs.get_paginator("filter_log_events").paginate(
    logGroupName=f"/aws/bedrock-agentcore/runtimes/{rid}-DEFAULT",
    startTime=int((time.time() - 3600) * 1000), filterPattern="?ERROR ?Error ?Exception ?Traceback")
events = [e for p in pages for e in p["events"]]
print(len(events), "matching log lines in the last hour")
for e in events[-4:]:
    print("\n---", time.strftime("%H:%M:%S", time.localtime(e["timestamp"] / 1000)))
    try:
        d = json.loads(e["message"])
        text = "\n".join(str(d[k]) for k in ("message", "errorType", "errorMessage") if k in d)
        text += "\n" + "\n".join(map(str, d.get("stackTrace", [])[-4:]))
    except (ValueError, TypeError, AttributeError):
        text = e["message"]
    print(re.sub(r"\d{12}", "<account>", text)[-1500:])
