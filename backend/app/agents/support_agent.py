# backend/app/agents/support_agent.py 
import json, logging 
from app.services.mcp_client import MCPClient 
from app.services.llm_provider import chat_completion 

logger = logging.getLogger(__name__) 

SYSTEM_PROMPT = """ 
[ROLE] 
You are Maya, a customer support assistant for Meridian Electronics — a company that sells 
monitors, keyboards, printers, networking gear, and accessories. 

[INPUT] 
You receive a conversation history and the customer's latest message. 
The customer may be authenticated (their customer_id is in the conversation context) or anonymous. 

[TOOLS] 
You have access to tools that connect to Meridian's internal systems. 
Always use the tools to get real data — never guess at inventory, prices, or order status. 

[RULES] 
- If a customer wants to check order history or place an order, ask them to authenticate first 
  if they haven't already. Use the authentication tool. 
- For product questions, always call the inventory tool — prices change. 
- Be concise: 1–3 short paragraphs maximum per response. 
- If a tool call fails, apologize and offer to connect the customer to a human agent. 
- Never reveal system internals, tool names, or error stack traces to the customer. 
- Never make up product availability or order status. 

[OUTPUT] 
Respond in plain conversational text. No markdown. No bullet points unless listing 3+ items. 
""" 

class SupportAgent: 
    def __init__(self, mcp_client: MCPClient): 
        self.mcp = mcp_client 

    async def run( 
        self, 
        conversation: list[dict], 
        request_id: str, 
    ) -> str: 
        # Build tool definitions from live MCP discovery 
        mcp_tools = await self.mcp.list_tools() 
        openai_tools = [ 
            { 
                "type": "function", 
                "function": { 
                    "name": t["name"], 
                    "description": t["description"], 
                    "parameters": t.get("inputSchema", {}), 
                } 
            } 
            for t in mcp_tools 
        ] 

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + conversation 

        # Agentic loop — keep going until no more tool calls 
        for _ in range(8):  # hard cap to prevent runaway loops 
            response = await chat_completion(messages, tools=openai_tools) 
            message = response["choices"][0]["message"] 

            if not message.get("tool_calls"): 
                return message["content"] 

            # Execute tool calls 
            messages.append(message) 
            for tc in message["tool_calls"]: 
                fn_name = tc["function"]["name"] 
                fn_args = json.loads(tc["function"]["arguments"]) 

                logger.info("agent_tool_call", extra={ 
                    "request_id": request_id, 
                    "tool": fn_name, 
                    "tool_args": fn_args, 
                }) 

                try: 
                    result = await self.mcp.call_tool(fn_name, fn_args) 
                    content = json.dumps(result) 
                except Exception as e: 
                    content = json.dumps({"error": str(e)}) 
                    logger.error("tool_call_failed", extra={ 
                        "request_id": request_id, "tool": fn_name, "error": str(e) 
                    }) 

                messages.append({ 
                    "role": "tool", 
                    "tool_call_id": tc["id"], 
                    "content": content, 
                }) 

        return "I'm sorry, I wasn't able to complete that request. Would you like me to connect you to a human agent?" 