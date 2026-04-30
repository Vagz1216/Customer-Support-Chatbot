# backend/app/main.py 
from fastapi import FastAPI 
from app.api.chat import router 
import logging, json 

logging.basicConfig(level="INFO", format='%(message)s') 

app = FastAPI(title="Meridian Support API") 
app.include_router(router, prefix="/api") 

@app.get("/")
async def root():
    return {"message": "Meridian Support API is running. Access /api/chat for the chatbot endpoints."}