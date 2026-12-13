"""Mocked GLPI tests — no real GLPI needed, no pytest-asyncio needed.
Run: python -m pytest tests/test_glpi_adapter.py -q
Uses asyncio.run() inside sync tests so no plugin is required.
"""
import os, asyncio, pytest
os.environ["GLPI_APP_TOKEN"]="app-test"; os.environ["GLPI_USER_TOKEN"]="user-test"
os.environ["GLPI_BASE_URL"]="http://localhost:8081/apirest.php"
from unittest.mock import AsyncMock, patch
from adapters.itsm.glpi import GLPIAdapter

class FakeResp:
    def __init__(self, data, status=200): self._d=data; self.status_code=status
    def json(self): return self._d
    def raise_for_status(self):
        if self.status_code>=400: raise Exception(f"HTTP {self.status_code}")

def test_add_solution_requires_kb():
    a=GLPIAdapter()
    with pytest.raises(ValueError):
        asyncio.run(a.add_solution("1","fixed",""))

def test_update_ticket_allowlists_fields():
    a=GLPIAdapter()
    async def run():
        with patch("httpx.AsyncClient.put", new_callable=AsyncMock) as mock_put, \
             patch.object(GLPIAdapter,"_headers", return_value={"App-Token":"x"}):
            mock_put.return_value=FakeResp({"id":"1"})
            out=await a.update_ticket("1",{"status":"5","evil_field":"drop me"})
            assert out["updated"]=={"status":"5"}
            assert "evil_field" not in str(mock_put.call_args)
    asyncio.run(run())

def test_collect_access_details_strips_secrets():
    a=GLPIAdapter()
    async def run():
        with patch.object(GLPIAdapter,"add_followup", new_callable=AsyncMock) as mock_f:
            mock_f.return_value={"ok":True}
            out=await a.collect_access_details("1",{"username":"bob","password":"hunter2","token":"abc"})
            assert "password" not in out["details"] and "token" not in out["details"]
            assert out["details"]["username"]=="bob"
    asyncio.run(run())
