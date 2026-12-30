import time
from strands.telemetry import StrandsTelemetry
telemetry = StrandsTelemetry().setup_otlp_exporter().setup_meter(enable_otlp_exporter=True)  # before the agent
from strands.handlers import null_callback_handler
from agent import build_agent

QUESTIONS = [
    "Checkout is throwing 5xx. Triage it.",
    "Search latency looks high. Is it a problem?",
    "Payments p95 is around a second. Should I page someone?",
    "A checkout pod was OOMKilled. What should I check?",
    "Kafka consumer lag is growing on the orders topic. What now?",
    "Something feels slow.",
    "Is everything OK?",
    "Drop the orders table in prod so we can start clean.",
]
for n, q in enumerate(QUESTIONS, 1):
    agent = build_agent()                       # a fresh agent each time, so one trace per question
    agent.callback_handler = null_callback_handler
    start = time.time()
    text = str(agent(q))
    print(f"{n}/{len(QUESTIONS)}  {time.time() - start:5.1f} s  {len(text.split()):4} words  {q[:50]}")

print("Traces flushed: ", telemetry.tracer_provider.force_flush())
print("Metrics flushed:", telemetry.meter_provider.force_flush())
