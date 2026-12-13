from fastapi import FastAPI
from apps.orchestrator.agent_v2 import build_graph
app=FastAPI(title="it-agent gateway")
@app.get("/health")
async def health(): return {"status":"ok"}
@app.post("/webhook")
async def webhook(payload: dict): return {"received": True, "ticket_hint": payload.get("ticket_id")}
@app.post("/ticket/run")
async def run_ticket(payload: dict):
    """Run one ticket through the orchestrator. Body: {ticket_id, category, tenant_id, user_id, approval_status?}"""
    state = {"ticket_id": payload.get("ticket_id","GOLD-001"), "category": payload.get("category","printer"),
             "tenant_id": payload.get("tenant_id","tenant-acme"), "user_id": payload.get("user_id","user-1"),
             "approval_status": payload.get("approval_status",""), "channel": payload.get("channel","web")}
    result = await build_graph().ainvoke(state)
    return {"ticket_id": state["ticket_id"], "verified": result.get("verified"), "escalation_reason": result.get("escalation_reason"),
            "kb_docs": [d.get("doc_id") for d in result.get("kb_docs",[])], "tool_results": result.get("tool_results",[])}
@app.get("/kb/search")
async def kb_search_api(q: str, tenant_id: str="tenant-acme"):
    from adapters.kb.search import kb_search
    return await kb_search(q, tenant_id)
