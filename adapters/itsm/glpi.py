"""GLPI ITSM adapter — implements BaseITSMAdapter contract.

GLPI REST API (https://glpi-project.org/documentation):
- Auth: POST /initSession  with headers:
    Authorization: user_token <GLPI_USER_TOKEN>
    App-Token: <GLPI_APP_TOKEN>
  Returns {"session_token": "..."} — used as Session-Token header for all calls.
- Tickets: GET /Ticket/{id}, PUT /Ticket/{id}
- Followup: POST /Ticket/{id}/ITILFollowup  {"input": {"content": "...", "is_private": 1}}
- Solution: POST /Ticket/{id}/ITILSolution {"input": {"content": "..."}}
  Note: KB link is stored in solution content as "[KB: <doc_id>]" — GLPI has no
  native kb_doc_id field on ITILSolution, so we embed it for traceability.
- Assets: GET /Computer/{id} (fallback: GET /Ticket/{id} -> computers_id)

Env:
  GLPI_BASE_URL   e.g. http://localhost:8081/apirest.php  (no trailing slash)
  GLPI_APP_TOKEN  App-Token from GLPI > Setup > General > API
  GLPI_USER_TOKEN User token from GLPI > Users > <user> > Remote access keys > API token
  GLPI_VERIFY_SSL true/false (default true; set false for self-signed lab certs)

No agent logic lives here. Only GLPI <-> BaseITSMAdapter translation.
"""
import os, httpx
from typing import Dict, Any
from adapters.itsm.base import BaseITSMAdapter

class GLPIAdapter(BaseITSMAdapter):
    def __init__(self, base_url=None, app_token=None, user_token=None, verify_ssl=True):
        self.base_url = (base_url or os.getenv("GLPI_BASE_URL", "http://localhost:8081/apirest.php")).rstrip("/")
        self.app_token = app_token or os.getenv("GLPI_APP_TOKEN", "")
        self.user_token = user_token or os.getenv("GLPI_USER_TOKEN", "")
        self.verify_ssl = os.getenv("GLPI_VERIFY_SSL", "true" if verify_ssl else "false").lower() == "true"
        self._session_token = None
        if not self.app_token or not self.user_token:
            raise ValueError("GLPI_APP_TOKEN and GLPI_USER_TOKEN must be set (env or .env)")

    async def _headers(self, with_session=True):
        h = {"App-Token": self.app_token, "Content-Type": "application/json"}
        if with_session:
            if not self._session_token:
                await self._init_session()
            h["Session-Token"] = self._session_token
        return h

    async def _init_session(self):
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            r = await c.post(f"{self.base_url}/initSession",
                             headers={"App-Token": self.app_token, "Authorization": f"user_token {self.user_token}"})
            r.raise_for_status()
            self._session_token = r.json()["session_token"]

    async def _kill_session(self):
        if not self._session_token: return
        try:
            async with httpx.AsyncClient(verify=self.verify_ssl, timeout=5) as c:
                await c.get(f"{self.base_url}/killSession", headers=await self._headers())
        finally:
            self._session_token = None

    async def get_ticket(self, ticket_id: str) -> Dict[str, Any]:
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            r = await c.get(f"{self.base_url}/Ticket/{ticket_id}", headers=await self._headers())
            r.raise_for_status(); d = r.json()
        # Normalise GLPI fields -> agent contract
        return {"ticket_id": str(d.get("id", ticket_id)), "name": d.get("name"),
                "category": d.get("itilcategories_id"), "status": str(d.get("status")),
                "priority": d.get("priority"), "requester": d.get("users_id_recipient"),
                "asset_id": str(d.get("computers_id")) if d.get("computers_id") else None,
                "description": d.get("content"), "raw": d}

    async def update_ticket(self, ticket_id: str, fields: Dict[str, Any]) -> Dict[str, Any]:
        # Map agent fields -> GLPI Ticket fields. Only allowlist, never free-form.
        allowed = {"status": "status", "priority": "priority", "category": "itilcategories_id",
                   "assigned_to": "users_id_assign", "name": "name", "content": "content"}
        _sm={"new":1,"assigned":2,"processing":2,"planned":3,"pending":4,"escalated":4,"solved":5,"resolved":5,"closed":6}; fields=dict(fields); 
        if "status" in fields: v=fields["status"]; fields["status"]=int(v) if isinstance(v,str) and v.isdigit() else _sm.get(v.lower(), 2) if isinstance(v,str) else v; payload = {"input": {allowed[k]: v for k, v in fields.items() if k in allowed}}
        if not payload["input"]:
            return {"ticket_id": ticket_id, "updated": {}, "note": "no mappable fields"}
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            r = await c.put(f"{self.base_url}/Ticket/{ticket_id}", headers=await self._headers(), json=payload)
            r.raise_for_status()
        return {"ticket_id": ticket_id, "updated": payload["input"], "glpi": r.json()}

    async def get_asset(self, asset_id: str) -> Dict[str, Any]:
        # GLPI assets are Computer / Monitor / Printer / Phone by type. Try Computer, then Printer.
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            for itemtype in ("Computer", "Printer", "Monitor", "Phone"):
                r = await c.get(f"{self.base_url}/{itemtype}/{asset_id}", headers=await self._headers())
                if r.status_code == 200:
                    d = r.json(); return {"asset_id": str(d.get("id", asset_id)), "itemtype": itemtype,
                                           "name": d.get("name"), "status": str(d.get("states_id")),
                                           "serial": d.get("serial"), "raw": d}
        return {"asset_id": asset_id, "status": "not_found"}

    async def add_followup(self, ticket_id: str, note: str, visibility: str = "internal") -> Dict[str, Any]:
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            r = await c.get(f"{self.base_url}/Ticket/{ticket_id}/ITILFollowup/", headers=await self._headers())
            if r.status_code == 200 and isinstance(r.json(), list):
                if any(f.get("content") == note for f in r.json()):
                    return {"ticket_id": ticket_id, "note": note, "visibility": visibility, "deduped": True}
        payload = {"input": {"itemtype": "Ticket", "items_id": int(ticket_id), "content": note, "is_private": 1 if visibility == "internal" else 0}}
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            r = await c.post(f"{self.base_url}/Ticket/{ticket_id}/ITILFollowup", headers=await self._headers(), json=payload)
            r.raise_for_status()
        return {"ticket_id": ticket_id, "note": note, "visibility": visibility, "glpi": r.json()}

    async def add_solution(self, ticket_id: str, solution: str, kb_doc_id: str) -> Dict[str, Any]:
        if not kb_doc_id:
            raise ValueError("kb_doc_id is required — GLPI solution must cite KB")
        content = f"{solution}\n\n[KB: {kb_doc_id}] [Agent: it-agent-mcp-v2]"
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            r = await c.get(f"{self.base_url}/Ticket/{ticket_id}/ITILSolution/", headers=await self._headers())
            if r.status_code == 200 and isinstance(r.json(), list) and r.json():
                return {"ticket_id": ticket_id, "solution": solution, "kb_doc_id": kb_doc_id, "deduped": True, "glpi": r.json()[0]}
        payload = {"input": {"itemtype": "Ticket", "items_id": int(ticket_id), "content": content}}
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=10) as c:
            r = await c.post(f"{self.base_url}/Ticket/{ticket_id}/ITILSolution", headers=await self._headers(), json=payload)
            r.raise_for_status()
        await self.update_ticket(ticket_id, {"status": "solved"})
        return {"ticket_id": ticket_id, "solution": solution, "kb_doc_id": kb_doc_id, "glpi": r.json()}

    async def assign_ticket(self, ticket_id: str, queue: str) -> Dict[str, Any]:
        # GLPI has no "queue" — map queue name to group via group_id if numeric, else followup + note.
        if str(queue).isdigit():
            return await self.update_ticket(ticket_id, {"assigned_to": queue})
        await self.add_followup(ticket_id, f"Assigned to queue/group: {queue}")
        return {"ticket_id": ticket_id, "queue": queue, "status": "assigned (followup)"}

    async def collect_access_details(self, ticket_id: str, details: dict) -> Dict[str, Any]:
        # Never store secrets in GLPI. Store only non-secret metadata as followup.
        safe = {k: v for k, v in details.items() if "password" not in k.lower() and "token" not in k.lower() and "secret" not in k.lower()}
        await self.add_followup(ticket_id, f"Access details collected: {safe}")
        return {"ticket_id": ticket_id, "details": safe, "status": "collected (secrets excluded)"}
