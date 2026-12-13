from typing import TypedDict, List, Optional, Dict, Any
class AgentState(TypedDict, total=False):
    tenant_id: str; ticket_id: str; user_id: str; channel: str
    category: str; urgency: str; risk: str; confidence: float
    kb_docs: List[Dict[str, Any]]; plan: List[Dict[str, Any]]
    tool_results: List[Dict[str, Any]]; verified: bool
    verification_evidence: str; retry_count: int
    approval_status: str; escalation_reason: Optional[str]; solution: str
