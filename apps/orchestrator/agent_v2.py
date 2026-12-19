"""Orchestrator v2 - LangGraph. LLM reasons, LangGraph controls, MCP executes."""
from langgraph.graph import StateGraph, END
from apps.orchestrator.state import AgentState
from apps.orchestrator.guardrails import check_confidence, call_tool, MAX_RETRIES
async def intake(s): return {**s, "retry_count":0}
async def classify(s):
    # TODO: replace with structured LLM classify
    return {**s, "category": s.get("category","printer"), "urgency":"medium","risk":"low","confidence":0.85}
async def kb_lookup(s):
    r=await call_tool("kb","kb_search",{"query":s.get("category",""),"tenant_id":s.get("tenant_id","mock")},state=s)
    return {**s, "kb_docs": r.get("docs",[])}
SENSITIVE={"password reset","account unlock","access request","group membership"}
async def approval(s):
    if s.get("category") in SENSITIVE and s.get("approval_status") not in ("approved","rejected"):
        await call_tool("itsm","add_followup",{"ticket_id":s["ticket_id"],"note":f"APPROVAL REQUIRED: {s.get('category')} is a sensitive action. Human approval needed before execution. [Agent: it-agent-mcp-v2]"},state=s)
        await call_tool("itsm","ticket_update",{"ticket_id":s["ticket_id"],"fields":{"status":"pending"}},state=s)
        return {**s, "escalation_reason":"awaiting human approval", "approval_status":"pending"}
    if s.get("approval_status")=="rejected":
        return {**s, "escalation_reason":"approval rejected by human"}
    return s
async def plan(s):
    if not s.get("kb_docs"): return {**s, "escalation_reason":"KB gap: no grounding doc"}
    return {**s, "plan":[{"server":"device","tool":"check_status","args":{"asset_id":s["ticket_id"],"device_type":s.get("category","")}}]}
async def execute(s):
    out=[]
    for st in s.get("plan",[]): out.append(await call_tool(st["server"],st["tool"],st["args"],state=s))
    return {**s, "tool_results":out}
async def verify(s):
    e=await call_tool("device","check_status",{"asset_id":s["ticket_id"],"device_type":s.get("category","")},state=s)
    return {**s, "verified": e.get("status") in ("online","healthy","ok"), "verification_evidence":str(e)}
async def close(s):
    kb=s["kb_docs"][0]["doc_id"] if s.get("kb_docs") else ""
    await call_tool("itsm","add_solution",{"ticket_id":s["ticket_id"],"solution":s.get("solution","Resolved per KB"),"kb_doc_id":kb},state=s)
    await call_tool("itsm","ticket_update",{"ticket_id":s["ticket_id"],"fields":{"status":"resolved"}},state=s); return s
async def escalate(s):
    await call_tool("itsm","add_followup",{"ticket_id":s["ticket_id"],"note":f"Escalated: {s.get('escalation_reason','verification failed')}"},state=s)
    await call_tool("itsm","ticket_update",{"ticket_id":s["ticket_id"],"fields":{"status":"escalated"}},state=s); return s
def _verify_route(s): return "close" if s.get("verified") else ("escalate" if s.get("retry_count",0)>=MAX_RETRIES else "retry")
def _plan_route(s):
    if s.get("approval_status")=="pending": return "end"
    if s.get("escalation_reason"): return "escalate"
    if check_confidence(s)=="HITL": return "escalate"  # wire Approval node here in prod
    return "execute"
def build_graph():
    g=StateGraph(AgentState)
    for n,f in [("intake",intake),("classify",classify),("kb_lookup",kb_lookup),("approval",approval),("plan",plan),("execute",execute),("verify",verify),("close",close),("escalate",escalate)]: g.add_node(n,f)
    g.set_entry_point("intake"); g.add_edge("intake","classify"); g.add_edge("classify","kb_lookup"); g.add_edge("kb_lookup","approval"); g.add_edge("approval","plan")
    g.add_conditional_edges("plan",_plan_route,{"execute":"execute","escalate":"escalate","end":END}); g.add_edge("execute","verify")
    g.add_conditional_edges("verify",_verify_route,{"close":"close","retry":"execute","escalate":"escalate"}); g.add_edge("close",END); g.add_edge("escalate",END); return g.compile()
