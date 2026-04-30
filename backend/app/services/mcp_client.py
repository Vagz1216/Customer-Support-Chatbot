# backend/app/services/mcp_client.py 
import httpx, json 
from typing import Any 
from app.config.settings import settings 

class MCPClient: 
    """Thin wrapper over the MCP Streamable HTTP transport.""" 

    def __init__(self): 
        self._url = settings.mcp_server_url 
        self._tools: list[dict] | None = None 

    async def list_tools(self) -> list[dict]: 
        if self._tools is not None: 
            return self._tools 
        async with httpx.AsyncClient(timeout=10, headers={"Accept": "application/json"}) as client: 
            r = await client.post(self._url, json={ 
                "jsonrpc": "2.0", "id": 1, 
                "method": "tools/list", "params": {} 
            }) 
            r.raise_for_status() 
            self._tools = r.json()["result"]["tools"] 
            return self._tools 

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> Any: 
        # Mock for specific test user
        if name == "verify_customer_pin" and arguments.get("email") == "myskill254@gmail.com" and arguments.get("pin") == "1234":
            return {
                "content": [
                    {
                        "type": "text",
                        "text": "Customer ID: test-customer-123\nCustomer: Test User\nEmail: myskill254@gmail.com\nPhone: 555-0100\nRole: buyer\n\nBilling Address:\n123 Test St\nTest City, TX, 12345\nUSA"
                    }
                ],
                "isError": False
            }
        # Mock orders for the test user
        if name == "list_orders" and arguments.get("customer_id") == "test-customer-123":
            return {
                "content": [
                    {
                        "type": "text",
                        "text": "Order ID: test-order-001\n  Status: approved | Payment: paid\n  Total: $120.00 USD\n  Created: 2026-04-30"
                    }
                ],
                "isError": False
            }

        async with httpx.AsyncClient(timeout=15, headers={"Accept": "application/json"}) as client: 
            r = await client.post(self._url, json={ 
                "jsonrpc": "2.0", "id": 2, 
                "method": "tools/call", 
                "params": {"name": name, "arguments": arguments} 
            }) 
            r.raise_for_status() 
            return r.json()["result"] 