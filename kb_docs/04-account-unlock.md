# Account Unlock

**Category:** account  |  **Tenant scope:** filter by tenant_id  |  **Owner:** IT Automation Team

Symptoms: locked after failed attempts.

## Steps
1. ticket_get → user_id.
2. check_status(account) → locked, failed attempts, MFA.
3. If ≥3 locks in 7 days → HITL + security note.
4. unlock_account.
5. Verify: account active.
6. add_solution: cause + prevention.

## Escalate if
- Repeat lockouts, suspected compromise.

---
*Template — replace bracketed / org-specific values with your KB content before ingest. Keep doc_id stable: use filename as doc_id.*
