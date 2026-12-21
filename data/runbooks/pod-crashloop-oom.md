# Runbook: Pods in CrashLoopBackOff or OOMKilled

**Applies to:** containerised services on Kubernetes (EKS, GKE, AKS, OpenShift), especially JVM-based ones.
**Default severity:** SEV3 if other replicas are serving traffic; SEV2 if available replicas drop below the minimum.

## Symptoms
- Pods with status `CrashLoopBackOff`, or `OOMKilled` as the last termination reason.
- Restart count increasing on one or more replicas.
- Intermittent 5xx errors or latency spikes as pods leave and rejoin the load balancer.

## Likely causes
1. Memory limit too low for the workload, or a JVM heap set larger than the container limit leaves.
2. A memory leak introduced by a recent release.
3. A missing secret, config map or environment variable causing the app to exit on start.
4. A failing dependency during startup (database or config server unreachable).
5. Liveness probe too aggressive, killing a slow-starting app.

## Diagnosis (read-only)
1. Get the termination reason:
   - `kubectl get pods -n <namespace> -l app=<service>`
   - `kubectl describe pod <pod> -n <namespace>` (look at `Last State: Terminated, Reason:` and Events)
2. Read logs from the crashed container: `kubectl logs <pod> -n <namespace> --previous`.
3. For OOMKilled JVMs, compare the heap setting (`-Xmx` or `MaxRAMPercentage`) with the container memory limit. Heap plus metaspace, threads and off-heap memory must fit inside the limit.
4. Check memory over time in the monitoring tool: a steady climb points to a leak; a sudden jump points to a load or data change.
5. Check whether a release, config change or secret rotation happened recently.

## Mitigation
- **Limit too low:** raise the memory limit or lower the heap through a Git change, promoted the normal way.
- **Leak in a release:** request a revert through the change process.
- **Missing config or secret:** restore it through the secrets manager or GitOps repo.
- **Probe too aggressive:** increase `initialDelaySeconds` or add a startup probe through a config change.
- **Never** remove memory limits entirely; one leaking pod could then starve the whole node.

## Verification
- Restart count stable for 15 minutes.
- All replicas `Ready` and serving traffic.

## Escalation
- Owning service team for code-level leaks.
- Platform team if the node itself is under memory pressure.

## After the incident
- Alert on restart rate, not just pod status.
- Document the safe heap-to-limit ratio for the service (commonly heap at about 75% of the container limit).
