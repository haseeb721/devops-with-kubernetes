# Exercise 3.12: Logging (local equivalent)

The GKE command `gcloud container clusters update ... --logging=SYSTEM,WORKLOAD`
is BLOCKED — it only exists on GKE, and there is no GCP account / billing.
Local equivalent: logging is already ON via Loki + Promtail (installed in
ex. 2.10, namespace `monitoring`). Verified 2026-11-29 ~15:40 UTC with
`GET /loki/api/v1/query_range` (port-forward to Service `loki:3100`):

- `{namespace="project"}` (last 15 min): 2 streams — `todo-postgres`
  (postgres checkpoint log, 15:37:05 UTC) and `todo-backend`.
- `{namespace="exercises"}` (last 15 min): 1 stream — `log-output`
  reader stdout (timestamp line, 15:40:18 UTC).

So workload logs from both namespaces are being collected and are
queryable in Loki. No change was needed; this exercise is a
verification-only tag.
