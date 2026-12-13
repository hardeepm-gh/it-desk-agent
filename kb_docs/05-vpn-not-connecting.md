# VPN Not Connecting

**Category:** vpn  |  **Tenant scope:** filter by tenant_id  |  **Owner:** IT Automation Team

Symptoms: VPN fails, disconnects.

## Steps
1. ticket_get → device + profile.
2. check_status → client, profile, cert expiry.
3. reconnect_vpn; reset_vpn_profile only if KB says so.
4. Verify: VPN connected + internal resource reachable.

## Escalate if
- Cert expired, MFA failure, gateway outage. Never bypass cert checks.

---
*Template — replace bracketed / org-specific values with your KB content before ingest. Keep doc_id stable: use filename as doc_id.*
