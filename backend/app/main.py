# backend/app/main.py 
from fastapi import FastAPI 
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router 
import logging, json 

logging.basicConfig(level="INFO", format='%(message)s') 

app = FastAPI(title="Meridian Support API") 

# Allow CORS for Vercel frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, you might want to restrict this to your Vercel URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api") 

@app.get("/")
async def root():
    return {"message": "Meridian Support API is running. Access /api/chat for the chatbot endpoints."}