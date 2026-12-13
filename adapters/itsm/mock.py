from adapters.itsm.base import BaseITSMAdapter
class MockAdapter(BaseITSMAdapter):
    async def get_ticket(self, ticket_id): return {"ticket_id":ticket_id,"category":"printer","status":"open","requester":"user-1","asset_id":"printer-1"}
    async def update_ticket(self, ticket_id, fields): return {"ticket_id":ticket_id,"updated":fields}
    async def get_asset(self, asset_id): return {"asset_id":asset_id,"status":"online"}
    async def add_followup(self, ticket_id, note, visibility="internal"): return {"ticket_id":ticket_id,"note":note}
    async def add_solution(self, ticket_id, solution, kb_doc_id): return {"ticket_id":ticket_id,"solution":solution,"kb_doc_id":kb_doc_id}
