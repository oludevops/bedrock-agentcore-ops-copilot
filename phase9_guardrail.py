# Reuse the rules and the 11 tests from guardrail_tune.py. Only the refusal message changes.
src = open("guardrail_tune.py").read().split('print("Version 1')[0]
old = "I can't help with that request."
new = ("I can't help with that request. I don't run or suggest anything that erases production data "
       "or stops running workloads. If there's an incident behind it, tell me the service and the "
       "symptoms, and I'll help you triage it.")
assert src.count(old) == 1, "guardrail_tune.py is not what I expected"
exec(src.replace(old, new))
configure("STANDARD", "HIGH", True)
if run("DRAFT"):
    print("\nPASSED. New version:", b.create_guardrail_version(guardrailIdentifier=gid)["version"])
else:
    print("\nFAILED. Version 2 is still in use. Paste this output.")
