# Printer — Stuck Queue / Offline

**Category:** printer  |  **Tenant scope:** filter by tenant_id  |  **Owner:** IT Automation Team

Symptoms: jobs stuck, printer offline, false paper jam.

## Steps
1. ticket_get → confirm printer asset + requester.
2. check_status(printer) → queue length, online/offline.
3. clear_print_queue → only if queue > 0 and printer in scope.
4. Verify: check_status again → queue 0 + online.
5. add_followup + add_solution with this doc_id.

## Do NOT
- Do not reboot shared printer without policy approval.
- Do not delete user jobs without confirming scope.

## Escalate if
- Printer offline after 2 retries, hardware error, toner/drum fault.

---
*Template — replace bracketed / org-specific values with your KB content before ingest. Keep doc_id stable: use filename as doc_id.*
