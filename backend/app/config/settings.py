# backend/app/config/settings.py 
from pydantic_settings import BaseSettings 
from pydantic import Field 

class Settings(BaseSettings): 
    openai_api_key: str = ""
    openrouter_api_key: str = "" 
    cerebras_api_key: str = "" 
    groq_api_key: str = "" 
    mcp_server_url: str 
    environment: str = "development" 
    log_level: str = "INFO" 

    model_config = {"extra": "forbid"} 

settings = Settings() 