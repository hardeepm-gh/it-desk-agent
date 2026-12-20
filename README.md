# 🤖 Autonomous IT Service Desk Agent - MCP Powered

> **Fixes IT tickets without a live human agent** using Model Context Protocol (MCP), FastMCP, and autonomous tool orchestration.

---

## 🆕 V2 — Production (Governed, LangGraph + MCP)

V1 (below) still works as-is. V2 adds a production path alongside it — same idea, governed and multi-use-case.

**What V2 adds:**
- **Orchestrator:** LangGraph state machine — `intake -> classify -> kb_lookup -> plan -> execute -> verify -> close -> escalate`
- **Guardrails:** No tool runs without KB grounding + policy check. Verify fail → retry max 2 → escalate. Confidence < 0.70 → human-in-loop.
- **Policy:** OPA (`policies/agent.rego`). `reset_password` / `unlock_account` → `require_approval`.
- **MCP Client:** Real FastMCP Client when `MCP_*_URL` is set, local adapter fallback in lab. Same tool contracts in both modes.
- **15 L1 use cases:** Printer, WiFi, Password Reset, Account Unlock, VPN, Outlook/Email, Teams/Zoom AV, Laptop Slow/Disk, Software Install/Repair, Access Request, Group Membership, New Joiner, Hardware Request, Generic KB Self-Help.
- **KB:** 15 templates in `kb_docs/` — one file = one `doc_id`. Ingested to ChromaDB.

### V2 Quick Start

```bash
pip install -r requirements.txt
python scripts/ingest_kb.py   # Ingested 15 files -> ./data/chroma
python run.py                  # Gateway on :8000
```

### V2 Smoke Tests

```bash
curl "http://localhost:8000/health"
curl "http://localhost:8000/kb/search?q=printer"
curl -X POST http://localhost:8000/ticket/run -H "Content-Type: application/json" -d '{"ticket_id":"GOLD-001","category":"printer"}'
```

Expected: `{"status":"ok"}`, KB docs with `doc_id` like `01-printer-queue.md`, and `{"verified":true, "kb_docs":[...], ...}`.

### V2 Layout

```
apps/gateway/        FastAPI gateway
apps/orchestrator/   LangGraph graph, guardrails, MCP client
adapters/            ITSM (Mock / ServiceNow / Jira / Freshservice), Device, KB
mcp_servers/         v1 servers (stdio) — v2 servers use the same contracts
kb_docs/             15 KB templates
policies/            OPA policy
scripts/             KB ingest
evals/               Golden tickets
infra/               Docker Compose
config.yaml          Edit ONLY this for tenant + ITSM provider
```

### V2 Config

Edit only `config.yaml` for tenant + ITSM provider. Secrets via env vars — never commit them. See `.env.example`.

---

### Live GLPI Demo (Verified)

See [docs/DEMO.md](docs/DEMO.md).

### Agent Operations (Stop / Start / Test)

Dedicated agent container only. Shared GLPI, MariaDB, and Prometheus
are never touched.

    ./scripts/agent.sh stop
    ./scripts/agent.sh start
    ./scripts/agent.sh test
    ./scripts/agent.sh status

stop frees resources. start restarts and waits for rollout.
test checks health, creates a VPN ticket, verifies Solved.
Config backup in backup/agent. Image tar and webhook secret are
local only, gitignored. While stopped, tickets queue unsolved.

## 🎬 Demo (V1)

User: Fix T001

🤖 Autonomous Agent started for T001

🔧 itsm_get_ticket -> Ticket T001: printer queue stuck

🔧 device_check_device_status(U001) -> Printer D002: error - queue stuck

🔧 kb_search_kb(printer) -> Found runbook: Printer Troubleshooting

🔧 device_clear_print_queue(D002) -> Print queue cleared, online

🔧 itsm_close_ticket -> Ticket T001 closed

🎉 Ticket T001 RESOLVED WITHOUT HUMAN AGENT

### 🏗️ Architecture (V1)

This project uses **3 MCP Servers** communicating via stdio transport:

1. **ITSM Server (`itsm_server.py`)**
   - `list_open_tickets`, `get_ticket`, `add_note_to_ticket`, `close_ticket`
   - Manages ticket lifecycle in SQLite

2. **Device Server (`device_server.py`)**
   - `check_device_status`, `clear_print_queue`, `restart_wifi_service`, `flush_dns`, `reset_password`
   - Executes real fixes, updates device status, audit logs sensitive actions

3. **Knowledge Base Server (`kb_server.py`)**
   - `search_kb`, `list_all_runbooks`
   - Searches markdown runbooks in `knowledge_base/`

**Agent (`agent_simple.py`)** - Autonomous orchestrator that:
- Reads ticket -> Checks device -> Searches KB -> Executes fix -> Audits -> Closes ticket
- No human in the loop for L1 issues (printer, wifi, password)

### 📂 Project Structure (V1)

```
it-desk-agent/
├── agent_simple.py # Autonomous agent (no API key needed)
├── agent.py # LLM-powered version (requires OpenAI key)
├── setup.py # Creates SQLite DB + sample tickets
├── database/
│ └── tickets.db # tickets, devices, audit_logs
├── mcp_servers/
│ ├── itsm_server.py
│ ├── device_server.py
│ └── kb_server.py
├── knowledge_base/
│ ├── printer_troubleshooting.md
│ ├── wifi_troubleshooting.md
│ └── password_reset.md
└── .env
```

### 🚀 Quick Start (V1, No API Key Needed)

```bash
# 1. Install
pip install fastmcp python-dotenv openai

# 2. Setup DB
python setup.py

# 3. Run autonomous agent
python agent_simple.py
```

Then type:

```
T001  # Printer - queue stuck
T002  # Wifi - offline
T003  # Password reset
```

### 🧠 With LLM (Optional, V1)

If you have an OpenAI key with billing enabled:

```bash
echo "OPENAI_API_KEY=sk-..." > .env
python agent.py
```

### 🔒 Key Features for Interview

- MCP Protocol: Real-world use of Model Context Protocol with 3 servers
- Autonomous Tool Calling: Agent chains 5+ tools without human input
- Audit Logging: All sensitive actions (reset_password) logged to audit_logs table
- Knowledge-Grounded: Fix follows runbook from KB search, not hallucinated
- Deterministic + LLM: Two modes - rule-based (reliable) and LLM-based (flexible)
- Extensible: Add Slack/Jira MCP server without changing agent logic
- Governed (V2): OPA policy + KB grounding + verify-before-close + human-in-loop

### 📊 Database Schema (V1)

```
tickets(id, user_id, issue_type, description, status, priority)
devices(id, user_id, type, status)
audit_logs(ticket_id, action, note)
```

### 🛠️ Tech Stack

Python, FastMCP, SQLite, MCP stdio transport, OpenAI (optional), FastAPI, LangGraph, ChromaDB, OPA

Built by Hardeep Mohan - Demonstrates Agentic AI + MCP for IT Automation
