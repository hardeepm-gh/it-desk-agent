# Laptop Slow / Disk Full

**Category:** device  |  **Tenant scope:** filter by tenant_id  |  **Owner:** IT Automation Team

Symptoms: slow, disk almost full, high CPU.

## Steps
1. ticket_get → asset + OS.
2. check_device_health → CPU, memory, disk %, startup.
3. Safe cleanup: temp/cache, startup per KB.
4. Verify: disk/CPU improved.

## Do NOT
- Never delete user data. Never run unapproved cleaners.

## Escalate if
- Hardware fault, malware suspicion.

---
*Template — replace bracketed / org-specific values with your KB content before ingest. Keep doc_id stable: use filename as doc_id.*
