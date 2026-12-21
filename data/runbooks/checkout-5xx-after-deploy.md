# Runbook: Service returning 5xx errors after a deploy

**Applies to:** any customer-facing microservice deployed through GitOps (Argo CD) on Kubernetes, for example `checkout`.
**Default severity:** SEV2. Raise to SEV1 if the error rate is above 10% for more than 5 minutes on a revenue path.

## Symptoms
- HTTP 5xx error rate above 5% within 30 minutes of a deployment.
- p95 latency above 2 seconds, often alongside the errors.
- Alerts from the service's error-rate SLO (fast burn of the error budget).

## Likely causes
1. A configuration change shipped with the release (wrong endpoint, missing secret, bad feature flag).
2. A schema or contract mismatch with a downstream service or database.
3. A new dependency call that times out under production load.
4. A resource change in the release (lower CPU or memory limits) causing throttling or restarts.

## Diagnosis (read-only)
1. Confirm the timing: compare when the errors started with the last deploy.
   - `argocd app history <app-name>`
   - `kubectl rollout history deployment/<service> -n <namespace>`
2. Check that the new pods are healthy and not restarting:
   - `kubectl get pods -n <namespace> -l app=<service>`
   - `kubectl describe pod <pod> -n <namespace>` (look at Events and the last state)
3. Read the errors from the new version only:
   - `kubectl logs deployment/<service> -n <namespace> --since=30m | grep -iE "error|exception|timeout"`
4. Check downstream dependencies (payments, inventory, database) for latency or errors in the tracing tool. A failing dependency points away from the release.
5. Compare the release's config diff in Git with the previous version.

## Mitigation
- **If the errors started with the deploy:** request a revert to the previous Argo CD revision through the change process. A revert of a recent release is a pre-approved standard change on most teams, but confirm before acting.
- **If a dependency is the cause:** engage that service's on-call team. Do not revert your own release.
- **Never** delete pods in bulk, scale to zero, or edit resources directly in the cluster; Argo CD will overwrite manual changes and they bypass the audit trail.

## Verification
- Error rate back under 1% and p95 under the SLO threshold for 15 minutes.
- Synthetic checkout test passing.

## Escalation
- Checkout on-call after 15 minutes without mitigation.
- Incident commander for SEV1.

## After the incident
- Open a problem ticket and schedule a post-incident review within 5 business days.
- Add a pre-deploy check that would have caught the cause (contract test, config validation, or a release gate on the SLO).
