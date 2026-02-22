"""
Main entry point for running the chatbot API.
"""
import os
import uvicorn
from chatbot import app

if __name__ == "__main__":
    env = os.getenv("APP_ENV", "development")
    reload = env != "production"
    
    uvicorn.run(
        "chatbot:app",
        host="0.0.0.0",
        port=8000,
        reload=reload,
        log_level="info",
    )
