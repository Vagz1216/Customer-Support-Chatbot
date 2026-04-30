import pytest
from unittest.mock import AsyncMock, patch
from app.services.mcp_client import MCPClient

@pytest.mark.asyncio
async def test_mcp_list_tools():
    client = MCPClient()
    mock_response = AsyncMock()
    mock_response.json.return_value = {"result": {"tools": [{"name": "get_product"}]}}
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        tools = await client.list_tools()
        assert len(tools) == 1
        assert tools[0]["name"] == "get_product"
        
        # Test caching
        tools_cached = await client.list_tools()
        assert tools_cached == tools

@pytest.mark.asyncio
async def test_mcp_call_tool():
    client = MCPClient()
    mock_response = AsyncMock()
    mock_response.json.return_value = {"result": "Product details"}
    
    with patch("httpx.AsyncClient.post", return_value=mock_response):
        result = await client.call_tool("get_product", {"sku": "COM-0001"})
        assert result == "Product details"
