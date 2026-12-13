"""Real MCP client + local Tool Registry.

Two modes:
1. REMOTE (prod): if MCP_<SERVER>_URL env is set (e.g. MCP_ITSM_URL=http://localhost:8001),
   calls go over HTTP via FastMCP Client. This is the real MCP path.
2. LOCAL (lab): no URL set -> calls the same adapter/KB code the MCP servers wrap.
   Same tool names, same contracts, no HTTP needed. Swap to remote by setting env vars only.

Tool names are the contract. Agent logic never changes between modes.
"""
import os
from fastmcp import Client

SERVERS = {
    "itsm": os.getenv("MCP_ITSM_URL", ""),
    "device": os.getenv("MCP_DEVICE_URL", ""),
    "kb": os.getenv("MCP_KB_URL", ""),
    "approval": os.getenv("MCP_APPROVAL_URL", ""),
    "notification": os.getenv("MCP_NOTIFICATION_URL", ""),
    "analytics": os.getenv("MCP_ANALYTICS_URL", ""),
}

async def _remote(server: str, tool: str, args: dict):
    url = SERVERS.get(server)
    if not url:
        return None
    async with Client(url) as client:
        result = await client.call_tool(tool, args)
        # FastMCP returns list of content blocks; normalise to dict
        if isinstance(result, list) and result:
            first = result[0]
            text = getattr(first, "text", None) or str(first)
            try:
                import json as _j; return _j.loads(text)
            except Exception:
                return {"result": text}
        return result

async def _local(server: str, tool: str, args: dict):
    if server == "itsm":
        from adapters.itsm.factory import get_itsm_adapter
        a = get_itsm_adapter()
        if tool == "ticket_get": return await a.get_ticket(args["ticket_id"])
        if tool == "ticket_update": return await a.update_ticket(args["ticket_id"], args.get("fields", {}))
        if tool == "asset_get": return await a.get_asset(args["asset_id"])
        if tool == "add_followup": return await a.add_followup(args["ticket_id"], args["note"], args.get("visibility","internal"))
        if tool == "add_solution": return await a.add_solution(args["ticket_id"], args["solution"], args["kb_doc_id"])
        if tool == "assign_ticket": return await a.assign_ticket(args["ticket_id"], args["queue"])
        if tool == "collect_access_details": return await a.collect_access_details(args["ticket_id"], args["details"])
    if server == "device":
        from adapters.device.factory import get_device_adapter
        a = get_device_adapter()
        if tool == "check_status": return await a.check_status(args["asset_id"], args.get("device_type",""))
        if tool == "check_device_health": return await a.check_device_health(args["asset_id"])
        if tool == "clear_print_queue": return await a.clear_print_queue(args["asset_id"], args["printer_id"])
        if tool == "reset_wifi": return await a.reset_wifi(args["asset_id"], args["device_id"])
        if tool == "reset_password": return await a.reset_password(args["user_id"], args.get("require_change_on_login", True))
        if tool == "unlock_account": return await a.unlock_account(args["user_id"])
        if tool == "reconnect_vpn": return await a.reconnect_vpn(args["device_id"], args["profile"])
        if tool == "reset_vpn_profile": return await a.reset_vpn_profile(args["device_id"], args["profile"])
        if tool == "install_software": return await a.install_software(args["device_id"], args["software"], args["version"])
        if tool == "repair_app": return await a.repair_app(args["device_id"], args["app"])
        if tool == "uninstall_app": return await a.uninstall_app(args["device_id"], args["app"])
    if server == "kb":
        from adapters.kb.search import kb_search, kb_get_doc
        if tool == "kb_search": return await kb_search(args["query"], args.get("tenant_id","tenant-acme"), args.get("top_k",5))
        if tool == "kb_get_doc": return await kb_get_doc(args["doc_id"], args.get("tenant_id","tenant-acme"))
    if server == "approval":
        return {"ticket_id": args.get("ticket_id"), "action": args.get("action"), "status": "pending (local stub - wire Approval server webhook)"}
    if server == "notification":
        return {"channel": args.get("channel"), "status": "sent (local)"}
    if server == "analytics":
        return {"status": "ok (local)"}
    raise ValueError(f"Unknown tool: {server}.{tool}")

async def mcp_call(server: str, tool: str, args: dict):
    """Entry point used by guardrails.call_tool(). Remote first, local fallback."""
    remote = await _remote(server, tool, args)
    if remote is not None:
        return remote
    return await _local(server, tool, args)
