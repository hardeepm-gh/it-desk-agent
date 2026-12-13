# Password Reset

**Category:** password  |  **Tenant scope:** filter by tenant_id  |  **Owner:** IT Automation Team

Symptoms: forgot password, cannot log in.

## Steps
1. ticket_get → user_id (never from free-text name alone).
2. Identity verify per policy → request_approval (OPA require_approval).
3. reset_password → change-on-login = true.
4. Verify: account active + flag set.
5. add_solution WITHOUT password. Notify via secure channel.

## NEVER
- Never log, paste, or send password in ticket/chat/logs.

---
*Template — replace bracketed / org-specific values with your KB content before ingest. Keep doc_id stable: use filename as doc_id.*
