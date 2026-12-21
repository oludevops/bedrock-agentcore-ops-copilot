# Runbook: Database connection pool exhaustion

**Applies to:** Java or Node.js services using a connection pool (for example HikariCP) against Aurora, MariaDB, MySQL or PostgreSQL.
**Default severity:** SEV2.

## Symptoms
- Application errors such as `Connection is not available, request timed out` or `too many connections`.
- Rising request latency with low CPU on the application pods.
- Database `DatabaseConnections` metric at or near `max_connections`.
- Errors spread across several services that share the same database.

## Likely causes
1. A traffic spike or a scale-out of pods: each new pod opens its own pool, multiplying total connections.
2. A slow query holding connections longer than usual.
3. A connection leak in a new release (connections not returned to the pool).
4. A batch job or report running during business hours.

## Diagnosis (read-only)
1. Check total connections against the database limit (CloudWatch `DatabaseConnections` for RDS/Aurora).
2. Count pods per service: `kubectl get deploy -A` and look for a recent scale-out. Multiply replicas by pool size.
3. Find long-running queries:
   - MySQL/MariaDB: `SHOW FULL PROCESSLIST;`
   - PostgreSQL: `SELECT pid, now() - query_start AS duration, state, query FROM pg_stat_activity ORDER BY duration DESC LIMIT 10;`
4. Check whether a release went out in the last 24 hours that touched data access code.
5. Check the scheduler (Control-M, cron, Kubernetes CronJobs) for batch jobs running now.

## Mitigation
- **Batch job:** pause or reschedule it with the job owner's approval.
- **Leak in a new release:** request a revert through the change process.
- **Slow query:** escalate to the database team. Killing a session is a production change and needs their approval.
- **Scale-out:** cap the replica count or reduce pool size per pod through a config change, not by editing the cluster directly.
- **Do not** raise `max_connections` on the database without the DBA team; it increases memory use and can make the incident worse.

## Verification
- Database connections below 70% of the limit.
- Pool timeout errors stopped for 15 minutes.

## Escalation
- Database on-call (DBA) for any query termination or parameter change.
- Owning service team for a suspected leak.

## After the incident
- Set an alert at 80% of `max_connections`.
- Document the safe pool-size formula: replicas × pool size must stay well under the database limit.
