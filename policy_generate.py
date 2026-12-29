import re, time, boto3
ctl = boto3.client("bedrock-agentcore-control")
gw = next(g for g in ctl.list_gateways()["items"] if "OpsActions" in g["name"])
gw_arn = ctl.get_gateway(gatewayIdentifier=gw["gatewayId"])["gatewayArn"]
eng = next(e["policyEngineId"] for e in ctl.list_policy_engines()["policyEngines"] if "OpsPolicy" in e["name"])
hide = lambda s: re.sub(r"[0-9]{12}", "<account>", str(s))

RULE = ("Allow everyone to use create_incident_ticket. "
        "Allow everyone to use restart_service only when the environment is dev or staging.")
gen = ctl.start_policy_generation(policyEngineId=eng, name=f"restart_rule_{int(time.time())}",
                                  resource={"arn": gw_arn}, content={"rawText": RULE})
gid = gen["policyGenerationId"]
while (s := ctl.get_policy_generation(policyEngineId=eng, policyGenerationId=gid))["status"] == "GENERATING":
    time.sleep(5)
print("Status:", s["status"], hide(s.get("statusReasons") or ""), hide(s.get("findings") or ""))

assets = ctl.list_policy_generation_assets(policyEngineId=eng, policyGenerationId=gid)["policyGenerationAssets"]
with open("OpsCopilotRuntime/policies/generated.cedar.local", "w") as f:
    for a in assets:
        d = a.get("definition") or {}
        stmt = (d.get("cedar") or d.get("policy") or {}).get("statement", "(no policy generated)")
        f.write(stmt + "\n\n")
        print(f"\n--- for: {a.get('rawTextFragment')}\n{hide(stmt)}")
        for x in a.get("findings", []):
            print("    finding:", hide(x))
