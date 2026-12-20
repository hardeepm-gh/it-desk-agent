from fastapi import FastAPI, Request, BackgroundTasks
import json
from apps.orchestrator.agent_v2 import build_graph
app=FastAPI(title="it-agent gateway")
@app.get("/health")
async def health(): return {"status":"ok"}
_CATEGORY_RULES=[
 ("account unlock",["unlock","locked"]),
 ("password reset",["password"]),
 ("vpn not connecting",["vpn"]),
 ("outlook email",["outlook","email"]),
 ("teams zoom av",["teams","zoom"]),
 ("laptop slow disk full",["laptop slow","disk full","slow laptop"]),
 ("software install",["install"]),
 ("software repair",["repair","crash","not opening"]),
 ("access request",["access request","access to"]),
 ("group membership",["group membership","distribution list","security group"]),
 ("new joiner",["new joiner","onboarding","new starter"]),
 ("hardware request",["hardware","new laptop","monitor","headset","keyboard"]),
 ("wifi offline",["wifi","wi-fi","wireless"]),
 ("printer queue",["printer","printing"]),
]
def classify(text: str) -> str:
    t=(text or "").lower()
    for cat,keys in _CATEGORY_RULES:
        if any(k in t for k in keys): return cat
    return "generic kb selfhelp"
async def _run(payload: dict):
    if isinstance(payload.get("item"), dict):
        payload={**payload["item"], **{k:v for k,v in payload.items() if k!="item"}}
    ticket_id=str(payload.get("ticket_id") or payload.get("id") or payload.get("items_id") or "GOLD-001")
    category=payload.get("category") or classify(f"{payload.get('name','')} {payload.get('content','')} {payload.get('title','')}")
    state={"ticket_id":ticket_id,"category":category,"tenant_id":payload.get("tenant_id","tenant-acme"),
           "user_id":payload.get("user_id","user-1"),"approval_status":payload.get("approval_status",""),
           "channel":payload.get("channel","webhook")}
    result=await build_graph().ainvoke(state)
    return {"ticket_id":ticket_id,"category":category,"verified":result.get("verified"),
            "escalation_reason":result.get("escalation_reason"),
            "kb_docs":[d.get("doc_id") for d in result.get("kb_docs",[])],
            "tool_results":result.get("tool_results",[])}
@app.post("/webhook")
async def webhook(request: Request, background: BackgroundTasks):
    payload=json.loads(await request.body() or b"{}")
    item=payload.get("item",{}) if isinstance(payload.get("item"),dict) else payload
    key=f"{item.get('id') or item.get('ticket_id')}:{payload.get('event','new')}:{item.get('date_creation') or item.get('date_mod') or ''}"
    if key in _seen:
        return {"received":True,"duplicate":True,"key":key}
    _seen.add(key)
    background.add_task(_run_tracked, payload)
    return {"received":True,"duplicate":False}
_pending={}
_seen=set()
_orig_run=_run
async def _run_tracked(payload: dict):
    r=await _orig_run(payload)
    if r.get("escalation_reason")=="awaiting human approval":
        _pending[r["ticket_id"]]=payload
    return r
@app.post("/approval/{ticket_id}")
async def approval_endpoint(ticket_id: str, payload: dict, background: BackgroundTasks):
    decision=payload.get("decision","approved")
    original=_pending.pop(ticket_id, {"ticket_id":ticket_id,"name":payload.get("name",""),"category":payload.get("category","")})
    if isinstance(original.get("item"), dict):
        original={**original["item"]}
    original={**original, "ticket_id":ticket_id, "approval_status":decision}
    background.add_task(_orig_run, original)
    return {"ticket_id":ticket_id,"decision":decision,"resumed":True}
@app.get("/approval/pending")
async def approval_pending():
    return {"pending":list(_pending.keys())}
@app.post("/ticket/run")
async def run_ticket(payload: dict):
    return await _run(payload)
@app.get("/kb/search")
async def kb_search_api(q: str, tenant_id: str="tenant-acme"):
    from adapters.kb.search import kb_search
    return await kb_search(q, tenant_id)
