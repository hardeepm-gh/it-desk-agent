# WiFi — Offline / Cannot Connect

**Category:** wifi  |  **Tenant scope:** filter by tenant_id  |  **Owner:** IT Automation Team

Symptoms: cannot connect, intermittent, wrong SSID.

## Steps
1. ticket_get → device + user.
2. check_status → adapter state, SSID, last connection.
3. reset_wifi → reconnect to corporate SSID.
4. Verify: connected + IP + ping.
5. add_followup + add_solution.

## Escalate if
- Corporate SSID missing, cert error, AP outage.

---
*Template — replace bracketed / org-specific values with your KB content before ingest. Keep doc_id stable: use filename as doc_id.*
