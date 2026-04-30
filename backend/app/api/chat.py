# backend/app/api/chat.py 
from fastapi import APIRouter, Request, HTTPException 
from fastapi.responses import StreamingResponse 
from pydantic import BaseModel 
from uuid import uuid4 
import json, logging 

from app.agents.support_agent import SupportAgent 
from app.guardrails.input_guard import InputGuardrail 
from app.guardrails.output_guard import OutputGuardrail 
from app.services.mcp_client import MCPClient 

router = APIRouter() 
logger = logging.getLogger(__name__) 
input_guard = InputGuardrail() 
output_guard = OutputGuardrail() 
mcp_client = MCPClient() 
agent = SupportAgent(mcp_client) 

class ChatRequest(BaseModel): 
    conversation: list[dict]  # [{role: "user"|"assistant", content: "..."}] 
    message: str 
    user: dict | None = None

@router.post("/chat") 
async def chat(request: Request, body: ChatRequest): 
    request_id = request.headers.get("X-Request-ID", str(uuid4())) 
    logger.info("request_start", extra={"request_id": request_id}) 

    # Input guardrail — fail closed 
    try: 
        guard_result = input_guard.validate(body.message) 
    except Exception as e: 
        logger.error("guardrail_error", extra={"request_id": request_id, "error": str(e)}) 
        raise HTTPException(status_code=500, detail="Safety check failed") 

    if guard_result.blocked: 
        logger.warning("guardrail_blocked", extra={ 
            "request_id": request_id, "reason": guard_result.reason 
        }) 
        raise HTTPException(status_code=400, detail="Message blocked by safety filter") 

    # Append user message to conversation 
    conversation = body.conversation + [{"role": "user", "content": body.message}] 

    # Inject Clerk user context if they are signed in via the web UI
    if body.user and body.user.get("email"):
        system_msg = f"The user is authenticated via web UI. Email: {body.user.get('email')}, Name: {body.user.get('name')}. They may still need to provide their PIN to the verify_customer_pin tool if they want to access orders."
        conversation = [{"role": "system", "content": system_msg}] + conversation

    # Run agent 
    try: 
        reply = await agent.run(conversation, request_id) 
    except Exception as e: 
        logger.error("agent_error", extra={"request_id": request_id, "error": str(e)}) 
        raise HTTPException(status_code=500, detail="Agent error") 

    # Output guardrail 
    out_check = output_guard.validate(reply) 
    if out_check.flagged: 
        logger.error("output_flagged", extra={"request_id": request_id, "reason": out_check.reason}) 
        reply = "I'm sorry, I encountered an issue preparing that response. Please try again." 

    logger.info("request_complete", extra={"request_id": request_id}) 
    return {"reply": reply, "request_id": request_id} 

@router.get("/health") 
async def health(): 
    checks: dict = {} 
    try: 
        await mcp_client.list_tools() 
        checks["mcp"] = "ok" 
    except Exception as e: 
        checks["mcp"] = f"error: {e}" 
    status = "healthy" if all(v == "ok" for v in checks.values()) else "degraded" 
    return {"status": status, "checks": checks} 