# backend/app/services/llm_provider.py 
import asyncio, logging 
from openai import AsyncOpenAI 
from app.config.settings import settings 

logger = logging.getLogger(__name__) 

PROVIDERS = [ 
    { 
        "name": "openai", 
        "client": lambda: AsyncOpenAI(api_key=settings.openai_api_key), 
        "model": "gpt-4o-mini", 
    }, 
    { 
        "name": "openrouter-llama", 
        "client": lambda: AsyncOpenAI( 
            api_key=settings.openrouter_api_key, 
            base_url="https://openrouter.ai/api/v1" 
        ), 
        "model": "meta-llama/llama-3.3-70b-instruct", 
    }, 
    { 
        "name": "groq", 
        "client": lambda: AsyncOpenAI( 
            api_key=settings.groq_api_key, 
            base_url="https://api.groq.com/openai/v1" 
        ), 
        "model": "llama-3.3-70b-versatile", 
    }, 
] 

FATAL = {"invalid_api_key", "account_suspended", "model_not_found"} 
TRANSIENT = {"rate_limit_exceeded", "timeout", "service_unavailable"} 
_blacklisted: set[str] = set() 

async def chat_completion(messages: list[dict], tools: list[dict] | None = None) -> dict: 
    for provider in PROVIDERS: 
        if provider["name"] in _blacklisted: 
            continue 
        for attempt in range(3): 
            try: 
                client = provider["client"]() 
                kwargs = { 
                    "model": provider["model"], 
                    "messages": messages, 
                    "max_tokens": 1000, 
                } 
                if tools: 
                    kwargs["tools"] = tools 
                    kwargs["tool_choice"] = "auto" 
                response = await client.chat.completions.create(**kwargs) 
                logger.info("llm_call_success", extra={ 
                    "provider": provider["name"], "attempt": attempt 
                }) 
                return response.model_dump() 
            except Exception as e: 
                err = str(e).lower() 
                if any(f in err for f in FATAL): 
                    _blacklisted.add(provider["name"]) 
                    logger.error("provider_blacklisted", extra={"provider": provider["name"]}) 
                    break 
                if attempt < 2 and any(t in err for t in TRANSIENT): 
                    await asyncio.sleep(2 ** attempt) 
                    continue 
                logger.warning("provider_fallback", extra={"provider": provider["name"], "error": str(e)}) 
                break 
    raise RuntimeError("All LLM providers failed") 