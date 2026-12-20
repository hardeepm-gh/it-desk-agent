# Autonomous IT Desk Agent - Live Demo (GLPI, In-Cluster)

Verified end-to-end in a Kind Kubernetes cluster (namespace aiops-m5).
A ticket created in GLPI is classified, grounded in the knowledge base,
executed, verified, and solved with no manual intervention. Sensitive
actions pause for human approval.

## Flow

User/API -> GLPI ticket -> webhook (cron 60s) -> it-desk-gateway
(FastAPI in-cluster, dedupe, async) -> LangGraph orchestrator ->
classify -> KB lookup (ChromaDB + MiniLM) -> sensitive check ->
human approval if password/unlock/access/group, else execute ->
verify -> solution + Solved. Gateway /metrics -> Prometheus.

## Verified Results

| Test | Ticket(s) | Result |
|---|---|---|
| Autonomous closed loop | 38 Account unlock | Solved, KB 04-account-unlock.md |
| Approval approve | 39 Password reset | Pending, then Solved, KB 03-password-reset.md |
| Approval reject | 40 Access payroll | Pending, then Escalated, never executed |
| Concurrency 10 parallel | 41-50 mixed L1 | 10/10 Solved in ~95s incl. cron |
| Idempotency | 51 Printer queue | Duplicate dropped, solutions stayed 1 |
| Observability | 52 VPN | Solved, Prometheus solved_total = 1, target UP |

## Governance

- Human gate: password, unlock, access, group never execute without
  approval. POST /approval/{ticket_id} decision approved/rejected.
- KB grounding: no grounding doc means escalation, not a guessed fix.
- Idempotency: duplicate webhooks acknowledged and dropped.
- Audit: every tool call logged tenant, ticket, tool, decision.
- Network policy: default-deny, only GLPI-gateway, gateway-GLPI,
  Prometheus-gateway allowed.
- Non-root UID 1000, all capabilities dropped.

## Metrics

Prometheus job it-desk-gateway scrapes /metrics every 15s:
processed, solved, escalated, approval_pending gauge,
approval_requests, webhook_duplicates, processing_duration.

## Runbook

kubectl exec -n aiops-m5 deploy/glpi-mariadb -- mariadb -uglpi -pglpi123 glpi -e "SELECT id,status,name FROM glpi_tickets ORDER BY id DESC LIMIT 5;"
kubectl logs -n aiops-m5 deploy/it-desk-gateway | grep -v /health | tail
kubectl port-forward -n aiops-m5 svc/prometheus 9090:9090

GLPI status: 1 New, 4 Pending, 5 Solved, 6 Closed.

## Deployment Notes

- Service port 80: GLPI URL allowlist rejects explicit ports.
- Webhook async: GLPI client times out after 5s.
- Model baked in image, HF_HOME=/app/.cache, offline, no egress.
- Memory limit 2Gi: OOM-killed at 512Mi default.
- Manifests: infra/k8s/it-desk-gateway.yaml
