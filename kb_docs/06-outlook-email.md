# Outlook / Email Not Working

**Category:** email  |  **Tenant scope:** filter by tenant_id  |  **Owner:** IT Automation Team

Symptoms: not syncing, cannot send/receive.

## Steps
1. ticket_get → mailbox + client.
2. check_status → mailbox, licence, sync errors.
3. KB-guided fix: repair profile, clear cache, re-auth.
4. Verify: new mail syncs + test mail flows.

## Do NOT
- Never delete mailbox/profile without HITL.

## Escalate if
- Mailbox missing, licence issue, server outage.

---
*Template — replace bracketed / org-specific values with your KB content before ingest. Keep doc_id stable: use filename as doc_id.*
