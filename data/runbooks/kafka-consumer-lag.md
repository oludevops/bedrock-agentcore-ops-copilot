# Runbook: Kafka consumer lag growing

**Applies to:** services consuming from Kafka or Amazon MSK topics (for example trade events, orders, notifications).
**Default severity:** SEV3, raised to SEV2 if downstream data is more than 15 minutes stale for a customer-visible feature.

## Symptoms
- Consumer group lag increasing steadily instead of returning to near zero.
- Downstream data delayed (reports, balances or notifications behind real time).
- Consumer pods healthy, but throughput (messages per second) lower than the produce rate.

## Likely causes
1. Producer traffic spike above what the consumers can process.
2. A slow downstream dependency (database or API) inside the consumer's processing loop.
3. Consumer group rebalancing repeatedly (pods restarting, or processing taking longer than `max.poll.interval.ms`).
4. A "poison" message that fails and is retried endlessly, blocking a partition.
5. Fewer consumer instances than partitions are being used effectively.

## Diagnosis (read-only)
1. Check lag per partition:
   - `kafka-consumer-groups.sh --bootstrap-server <broker> --describe --group <group>`
   - Lag on one partition only points to a poison message or a stuck consumer; lag on all partitions points to capacity.
2. Check for rebalances in the consumer logs: `grep -i "rebalanc" `.
3. Check pod restarts: `kubectl get pods -n <namespace> -l app=<consumer>`.
4. Compare produce rate and consume rate on the broker metrics (MSK CloudWatch metrics or Prometheus).
5. Check the latency of the consumer's downstream calls in the tracing tool.

## Mitigation
- **Capacity:** scale consumers up to the number of partitions (more consumers than partitions adds nothing) through the deployment config.
- **Poison message:** route it to the dead-letter topic if the service supports it. Skipping offsets is a data-loss decision and needs the service owner's approval.
- **Rebalance loop:** reduce batch size or increase `max.poll.interval.ms` through a config change.
- **Never** reset consumer group offsets without the owner's written approval; it can skip or replay financial events.

## Verification
- Lag trending down and back near zero.
- No rebalances for 15 minutes.

## Escalation
- Owning service team for offset or dead-letter decisions.
- Platform team for broker-side issues.

## After the incident
- Alert on lag growth rate, not just absolute lag.
- Add a dead-letter path if the service lacks one.
