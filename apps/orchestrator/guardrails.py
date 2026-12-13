import os, httpx
MAX_RETRIES=2; CONFIDENCE_THRESHOLD=0.70
OPA_URL=os.getenv("OPA_URL","http://opa:8181/v1/data/agent/allow")
OPA_ENABLED=os.getenv("OPA_ENABLED","false").lower()=="true"  # lab default: off, policy logic local
def check_confidence(state: dict) -> str:
    return "HITL" if state.get("confidence",0) < CONFIDENCE_THRESHOLD else "AUTO"
async def check_policy(state, server, tool, args):
    if not OPA_ENABLED:
        # Local mirror of policies/agent.rego for lab. Prod: set OPA_ENABLED=true + OPA_URL.
        if tool in {"reset_password","unlock_account"}: return {"decision":"require_approval"}
        return {"decision":"allow"}
    payload={"input":{"tenant_id":state.get("tenant_id"),"user_id":state.get("user_id"),"risk":state.get("risk","low"),"server":server,"tool":tool,"args":args}}
    async with httpx.AsyncClient(timeout=5) as c:
        r=await c.post(OPA_URL, json=payload); return r.json().get("result",{"decision":"deny"})
async def audit_log(state, server, tool, args, decision, result=None):
    print(f"[AUDIT] tenant={state.get('tenant_id')} ticket={state.get('ticket_id')} {server}.{tool} decision={decision}")
async def call_tool(server, tool, args, state=None):
    from apps.orchestrator.mcp_client import mcp_call
    state=state or {}
    d=await check_policy(state, server, tool, args)
    if d.get("decision")=="deny":
        await audit_log(state,server,tool,args,decision="deny"); raise PermissionError(f"OPA denied {server}.{tool}: {d.get('reason')}")
    if d.get("decision")=="require_approval":
        # Lab: log + proceed ONLY if caller set approval_status=approved. Prod: call Approval server + await webhook.
        if state.get("approval_status") != "approved":
            await audit_log(state,server,tool,args,decision="require_approval")
            raise PermissionError(f"Approval required for {server}.{tool} - set approval_status=approved after Approval server confirms")
    result=await mcp_call(server, tool, args)
    await audit_log(state,server,tool,args,decision="allow",result=result); return result
