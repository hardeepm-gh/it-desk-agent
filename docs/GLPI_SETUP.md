# GLPI Adapter — Setup (PR #3)

## 1. GLPI side (one-time)
1. GLPI > Setup > General > API: Enable REST API.
2. Create App-Token: Setup > General > API > Add — copy `GLPI_APP_TOKEN`.
3. Create API user: Administration > Users > <api-user> > Remote access keys > API token — copy `GLPI_USER_TOKEN`.
4. Give that user: Ticket read/write, Followup add, Solution add, Computer/Printer read.
   - Never use an admin token for the agent. Least privilege.
5. Note your base URL: `http://localhost:8081/apirest.php` (lab) or your GLPI host + `/apirest.php`.

## 2. Agent side
```bash
# .env (never commit)
GLPI_BASE_URL=http://localhost:8081/apirest.php
GLPI_APP_TOKEN=...
GLPI_USER_TOKEN=...
GLPI_VERIFY_SSL=true
ITSM_PROVIDER=glpi
```
```yaml
# config.yaml — edit ONLY this for provider
itsm:
  provider: glpi
```

## 3. Smoke test (lab, no agent needed)
```bash
python -c "from adapters.itsm.factory import get_itsm_adapter; print(type(get_itsm_adapter()).__name__)"
# Expected: GLPIAdapter (not MockAdapter)

python -m pytest tests/test_glpi_adapter.py -q
# Expected: mocked GLPI API tests pass, no real GLPI needed
```

## 4. Live test (real GLPI)
```bash
# Create a test ticket in GLPI first, note its ID, e.g. 123
curl -X POST http://localhost:8000/ticket/run -H "Content-Type: application/json" \
  -d '{"ticket_id":"123","category":"printer"}'
```
Expected: ticket in GLPI gets a followup + solution citing `[KB: 01-printer-queue.md]`, status updated.

## 5. Safety
- Adapter never sends passwords / tokens / secrets to GLPI — `collect_access_details` strips them.
- `add_solution` refuses without `kb_doc_id` — every close cites KB.
- `update_ticket` allowlists fields — agent cannot set arbitrary GLPI fields.
- `assign_ticket`: numeric queue -> `users_id_assign`; named queue -> followup note (GLPI has no queue concept).
- Session token is per-adapter instance, killed on demand via `_kill_session()`.
