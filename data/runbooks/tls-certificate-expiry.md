# Runbook: TLS certificate expired or about to expire

**Applies to:** ingress certificates, service-to-service mTLS, Java keystores and load balancer certificates.
**Default severity:** SEV1 if expired on a customer-facing endpoint; SEV3 if expiring within 14 days.

## Symptoms
- Clients failing with `certificate has expired`, `PKIX path building failed` (Java), or `SSL handshake failed`.
- A sudden drop to near-zero successful requests on one endpoint while the service itself is healthy.
- Synthetic monitors failing on TLS while internal health checks pass.
- Certificate-expiry alerts at 30, 14 and 7 days.

## Likely causes
1. Automatic renewal failed (cert-manager, ACM validation, or an expired DNS validation record).
2. A manually managed certificate nobody tracked.
3. A renewed certificate that was never deployed to every place it is used (for example a Java truststore or a second load balancer).
4. An intermediate CA certificate missing from the chain.

## Diagnosis (read-only)
1. Check the certificate the endpoint is actually serving:
   - `echo | openssl s_client -connect <host>:443 -servername <host> 2>/dev/null | openssl x509 -noout -subject -issuer -dates`
2. For Kubernetes with cert-manager:
   - `kubectl get certificate -A` (look for `READY=False`)
   - `kubectl describe certificate <name> -n <namespace>`
3. For AWS Certificate Manager: check the certificate's status and renewal eligibility in the ACM console.
4. For Java services: `keytool -list -v -keystore <keystore> | grep -A2 "Valid from"`.
5. Check whether the full chain is served: the `openssl s_client` output should show the intermediate certificate.

## Mitigation
- Deploy the renewed certificate through the normal pipeline or certificate manager. An expired customer-facing certificate is an emergency change: get emergency change approval, then act.
- If renewal failed on validation, fix the DNS or HTTP validation record, then trigger renewal.
- **Never** disable certificate verification on clients as a workaround.

## Verification
- `openssl s_client` shows the new expiry date.
- Synthetic monitors pass from at least two locations.
- Error rate back to normal.

## Escalation
- Security or PKI team for certificate issuance.
- Network team for load balancer changes.

## After the incident
- Inventory every certificate and where it is installed.
- Alert at 30, 14 and 7 days before expiry, routed to the owning team.
