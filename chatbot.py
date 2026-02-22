import os
import logging
import json
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, WebSocket, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse

from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, Session

from jose import jwt, JWTError
from passlib.context import CryptContext
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from openai import OpenAI
from prometheus_fastapi_instrumentator import Instrumentator
from tenacity import retry, stop_after_attempt, wait_exponential

# =========================
# CONFIGURATION
# =========================

class Settings(BaseSettings):
    APP_ENV: str = "production"
    DATABASE_URL: str
    SECRET_KEY: str
    OPENAI_API_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    LLM_PROVIDER: str = "openai"

    model_config = ConfigDict(env_file=".env")

settings = Settings()

# =========================
# LOGGING (Structured JSON)
# =========================

class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "time": self.formatTime(record),
        })

handler = logging.FileHandler("app.log")
handler.setFormatter(JSONFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger(__name__)

# =========================
# DATABASE
# =========================

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String, default="user")

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    message = Column(Text)
    response = Column(Text)

Base.metadata.create_all(bind=engine)

# =========================
# DEPENDENCY
# =========================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =========================
# SECURITY
# =========================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")
limiter = Limiter(key_func=get_remote_address)

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)

def create_token(data: dict):
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    data.update({"exp": expire})
    return jwt.encode(data, settings.SECRET_KEY, algorithm="HS256")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token: no subject")
        # Return the user object instead of payload
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# =========================
# PROMPT INJECTION GUARD
# =========================

BLOCKED_PATTERNS = [
    "ignore previous instructions",
    "reveal system prompt",
    "bypass safety"
]

def sanitize_prompt(user_input: str):
    lower = user_input.lower()
    for pattern in BLOCKED_PATTERNS:
        if pattern in lower:
            raise HTTPException(status_code=400, detail="Prompt injection detected")
    return user_input.strip()

# =========================
# OPENAI PROVIDER
# =========================

client = OpenAI(api_key=settings.OPENAI_API_KEY)

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def generate_response(prompt: str):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            timeout=15,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"OpenAI API error: {str(e)}")
        raise

# =========================
# MIDDLEWARE
# =========================

class SecureHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Strict-Transport-Security"] = "max-age=63072000"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        return response

# =========================
# FASTAPI APP
# =========================

app = FastAPI()
app.state.limiter = limiter

app.add_middleware(SecureHeadersMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Instrumentator().instrument(app).expose(app)

# =========================
# ERROR HANDLER
# =========================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(str(exc))
    if settings.APP_ENV == "production":
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})
    return JSONResponse(status_code=500, content={"detail": str(exc)})

# =========================
# AUTH ROUTES
# =========================

@app.post("/register")
def register(username: str, password: str, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    user = User(username=username, password=hash_password(password))
    db.add(user)
    try:
        db.commit()
        return {"msg": "User created successfully"}
    except Exception as e:
        db.rollback()
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create user")

@app.post("/login")
def login(username: str, password: str, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        token = create_token({"sub": user.username, "role": user.role})
        return {"access_token": token, "token_type": "bearer"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail="Login failed")

# =========================
# CHAT ROUTE (REST)
# =========================

@app.post("/chat")
@limiter.limit("10/minute")
def chat(request: Request, message: str,
         user: User = Depends(get_current_user),
         db: Session = Depends(get_db)):

    clean = sanitize_prompt(message)
    response = generate_response(clean)

    history = ChatHistory(
        user_id=user.id,
        message=clean,
        response=response
    )
    db.add(history)
    db.commit()

    return {"response": response}

# =========================
# WEBSOCKET CHAT
# =========================

@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket, token: str = None):
    # Authenticate WebSocket connection via query parameter or header
    if not token:
        await websocket.close(code=1008, reason="Unauthorized: no token provided")
        return
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
        if not username:
            await websocket.close(code=1008, reason="Unauthorized: invalid token")
            return
    except JWTError:
        await websocket.close(code=1008, reason="Unauthorized: token validation failed")
        return
    
    await websocket.accept()
    try:
        while True:
            message = await websocket.receive_text()
            clean = sanitize_prompt(message)
            response = generate_response(clean)
            await websocket.send_text(response)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await websocket.close(code=1011, reason="Internal server error")