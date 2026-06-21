from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
import httpx
import json
import asyncio
import base64

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'nive_ai')]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'nive-ai-super-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

# HuggingFace API Configuration
HF_API_URL = "https://4idn-my-lovable-api.hf.space/v1/chat/completions"

# Model Mapping - Friendly names to API model IDs
# Using confirmed working models from HuggingFace proxy
MODEL_MAPPING = {
    "ultra": {
        "id": "meta/llama-3.3-70b-instruct",
        "name": "Ultra",
        "description": "Most powerful, best for complex tasks"
    },
    "pro": {
        "id": "nvidia/llama-3.3-nemotron-super-49b-v1",
        "name": "Pro",
        "description": "High performance, excellent reasoning"
    },
    "balanced": {
        "id": "nvidia/nemotron-mini-4b-instruct",
        "name": "Balanced",
        "description": "Great balance of speed and quality"
    },
    "compact": {
        "id": "meta/llama-3.2-3b-instruct",
        "name": "Compact",
        "description": "Lightweight, quick responses"
    },
    "fast": {
        "id": "meta/llama-3.2-3b-instruct",
        "name": "Fast",
        "description": "Fastest responses, simple tasks"
    }
}

# Create the main app
app = FastAPI(title="Nive AI API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

security = HTTPBearer(auto_error=False)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== MODELS ====================

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: Optional[str]
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class MessageCreate(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    model_key: str = "balanced"
    message: str
    attachments: Optional[List[str]] = None

class RegenerateRequest(BaseModel):
    conversation_id: str
    model_key: str = "balanced"

class ConversationCreate(BaseModel):
    title: Optional[str] = "New Chat"

class ConversationUpdate(BaseModel):
    title: str

class ConversationResponse(BaseModel):
    id: str
    title: str
    model_key: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    reasoning_content: Optional[str] = None
    model_key: Optional[str] = None
    attachments: Optional[List[Dict[str, Any]]] = None
    created_at: datetime

# ==================== HELPERS ====================

def serialize_doc(doc: dict) -> dict:
    """Serialize MongoDB document for JSON response"""
    if doc is None:
        return None
    result = dict(doc)
    if '_id' in result:
        del result['_id']
    for key, value in result.items():
        if isinstance(value, datetime):
            result[key] = value.isoformat()
    return result

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str) -> str:
    payload = {
        'user_id': user_id,
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.now(timezone.utc)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    payload = decode_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user = await db.users.find_one({"id": payload['user_id']})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return serialize_doc(user)

async def get_optional_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get user if authenticated, None otherwise - for testing bypass"""
    if not credentials:
        return None
    
    payload = decode_token(credentials.credentials)
    if not payload:
        return None
    
    user = await db.users.find_one({"id": payload['user_id']})
    return serialize_doc(user) if user else None

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register", response_model=TokenResponse)
async def register(data: UserRegister):
    # Check if user exists
    existing = await db.users.find_one({"email": data.email.lower()})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_id = str(uuid.uuid4())
    user = {
        "id": user_id,
        "email": data.email.lower(),
        "password_hash": hash_password(data.password),
        "name": data.name or data.email.split('@')[0],
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.users.insert_one(user)
    
    token = create_token(user_id)
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user_id,
            email=user['email'],
            name=user['name'],
            created_at=user['created_at']
        )
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(data: UserLogin):
    user = await db.users.find_one({"email": data.email.lower()})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not verify_password(data.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_token(user['id'])
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user['id'],
            email=user['email'],
            name=user.get('name'),
            created_at=user['created_at']
        )
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(user: dict = Depends(get_current_user)):
    return UserResponse(
        id=user['id'],
        email=user['email'],
        name=user.get('name'),
        created_at=datetime.fromisoformat(user['created_at']) if isinstance(user['created_at'], str) else user['created_at']
    )

# ==================== MODEL ROUTES ====================

@api_router.get("/models")
async def get_models():
    """Get available AI models with friendly names"""
    return {
        "models": [
            {
                "key": key,
                "name": model["name"],
                "description": model["description"]
            }
            for key, model in MODEL_MAPPING.items()
        ]
    }

# ==================== CONVERSATION ROUTES ====================

@api_router.get("/conversations", response_model=List[ConversationResponse])
async def get_conversations(user: dict = Depends(get_current_user)):
    conversations = await db.conversations.find(
        {"user_id": user['id']}
    ).sort("updated_at", -1).to_list(100)
    
    result = []
    for conv in conversations:
        msg_count = await db.messages.count_documents({"conversation_id": conv['id']})
        result.append(ConversationResponse(
            id=conv['id'],
            title=conv['title'],
            model_key=conv.get('model_key', 'balanced'),
            created_at=conv['created_at'] if isinstance(conv['created_at'], datetime) else datetime.fromisoformat(conv['created_at']),
            updated_at=conv['updated_at'] if isinstance(conv['updated_at'], datetime) else datetime.fromisoformat(conv['updated_at']),
            message_count=msg_count
        ))
    
    return result

@api_router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(data: ConversationCreate, user: dict = Depends(get_current_user)):
    conv_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    
    conversation = {
        "id": conv_id,
        "user_id": user['id'],
        "title": data.title,
        "model_key": "balanced",
        "created_at": now,
        "updated_at": now
    }
    
    await db.conversations.insert_one(conversation)
    
    return ConversationResponse(
        id=conv_id,
        title=data.title,
        model_key="balanced",
        created_at=now,
        updated_at=now,
        message_count=0
    )

@api_router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str, user: dict = Depends(get_current_user)):
    conversation = await db.conversations.find_one({
        "id": conversation_id,
        "user_id": user['id']
    })
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = await db.messages.find(
        {"conversation_id": conversation_id}
    ).sort("created_at", 1).to_list(1000)
    
    return {
        "conversation": serialize_doc(conversation),
        "messages": [serialize_doc(msg) for msg in messages]
    }

@api_router.patch("/conversations/{conversation_id}")
async def update_conversation(
    conversation_id: str,
    data: ConversationUpdate,
    user: dict = Depends(get_current_user)
):
    result = await db.conversations.update_one(
        {"id": conversation_id, "user_id": user['id']},
        {"$set": {"title": data.title, "updated_at": datetime.now(timezone.utc)}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {"success": True}

@api_router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, user: dict = Depends(get_current_user)):
    result = await db.conversations.delete_one({
        "id": conversation_id,
        "user_id": user['id']
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Delete all messages in the conversation
    await db.messages.delete_many({"conversation_id": conversation_id})
    
    return {"success": True}

# ==================== CHAT ROUTES ====================

async def stream_hf_response(model_id: str, messages: List[dict]):
    """Stream response from HuggingFace API"""
    payload = {
        "model": model_id,
        "messages": messages,
        "stream": True
    }
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            'POST',
            HF_API_URL,
            json=payload,
            headers={"Content-Type": "application/json"}
        ) as response:
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    data_str = line[6:]
                    if data_str == '[DONE]':
                        yield 'data: [DONE]\n\n'
                        break
                    try:
                        chunk = json.loads(data_str)
                        yield f'data: {json.dumps(chunk)}\n\n'
                    except json.JSONDecodeError:
                        continue

@api_router.post("/chat/send")
async def send_message(
    data: ChatRequest,
    user: dict = Depends(get_current_user)
):
    """Send a message and get streaming response"""
    
    # Validate model
    if data.model_key not in MODEL_MAPPING:
        raise HTTPException(status_code=400, detail="Invalid model key")
    
    model_info = MODEL_MAPPING[data.model_key]
    
    # Get or create conversation
    if data.conversation_id:
        conversation = await db.conversations.find_one({
            "id": data.conversation_id,
            "user_id": user['id']
        })
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        # Create new conversation
        conv_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        
        # Generate title from first message (truncate to 50 chars)
        title = data.message[:50] + "..." if len(data.message) > 50 else data.message
        
        conversation = {
            "id": conv_id,
            "user_id": user['id'],
            "title": title,
            "model_key": data.model_key,
            "created_at": now,
            "updated_at": now
        }
        await db.conversations.insert_one(conversation)
    
    # Save user message
    user_msg_id = str(uuid.uuid4())
    user_message = {
        "id": user_msg_id,
        "conversation_id": conversation['id'],
        "role": "user",
        "content": data.message,
        "attachments": data.attachments,
        "created_at": datetime.now(timezone.utc)
    }
    await db.messages.insert_one(user_message)
    
    # Get conversation history for context
    history = await db.messages.find(
        {"conversation_id": conversation['id']}
    ).sort("created_at", 1).to_list(50)
    
    # Build messages for API
    api_messages = []
    for msg in history:
        api_messages.append({
            "role": msg['role'],
            "content": msg['content']
        })
    
    # Create placeholder for assistant message
    assistant_msg_id = str(uuid.uuid4())
    assistant_message = {
        "id": assistant_msg_id,
        "conversation_id": conversation['id'],
        "role": "assistant",
        "content": "",
        "reasoning_content": None,
        "model_key": data.model_key,
        "created_at": datetime.now(timezone.utc)
    }
    await db.messages.insert_one(assistant_message)
    
    # Update conversation
    await db.conversations.update_one(
        {"id": conversation['id']},
        {"$set": {
            "model_key": data.model_key,
            "updated_at": datetime.now(timezone.utc)
        }}
    )
    
    async def generate():
        full_content = ""
        reasoning_content = ""
        
        # Send initial metadata
        yield f'data: {json.dumps({"type": "meta", "conversation_id": conversation["id"], "message_id": assistant_msg_id, "user_message_id": user_msg_id})}\n\n'
        
        try:
            async for chunk_line in stream_hf_response(model_info['id'], api_messages):
                if chunk_line.startswith('data: '):
                    data_str = chunk_line[6:].strip()
                    if data_str == '[DONE]':
                        yield 'data: [DONE]\n\n'
                        break
                    try:
                        chunk = json.loads(data_str)
                        if 'choices' in chunk and len(chunk['choices']) > 0:
                            choice = chunk['choices'][0]
                            delta = choice.get('delta', {})
                            
                            # Extract content
                            content = delta.get('content', '')
                            if content:
                                full_content += content
                            
                            # Extract reasoning content if available
                            rc = delta.get('reasoning_content')
                            if rc:
                                reasoning_content += rc
                            
                            yield f'data: {json.dumps(chunk)}\n\n'
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f'data: {json.dumps({"error": str(e)})}\n\n'
        
        # Update assistant message with full content
        await db.messages.update_one(
            {"id": assistant_msg_id},
            {"$set": {
                "content": full_content,
                "reasoning_content": reasoning_content if reasoning_content else None
            }}
        )
    
    return StreamingResponse(
        generate(),
        media_type='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no'
        }
    )

@api_router.post("/chat/regenerate")
async def regenerate_response(
    data: RegenerateRequest,
    user: dict = Depends(get_current_user)
):
    """Regenerate the last assistant response"""
    
    # Validate model
    if data.model_key not in MODEL_MAPPING:
        raise HTTPException(status_code=400, detail="Invalid model key")
    
    model_info = MODEL_MAPPING[data.model_key]
    
    # Get conversation
    conversation = await db.conversations.find_one({
        "id": data.conversation_id,
        "user_id": user['id']
    })
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get messages and find the last assistant message to replace
    messages = await db.messages.find(
        {"conversation_id": data.conversation_id}
    ).sort("created_at", 1).to_list(100)
    
    if not messages:
        raise HTTPException(status_code=400, detail="No messages to regenerate")
    
    # Find last assistant message and remove it
    last_assistant_idx = None
    for i in range(len(messages) - 1, -1, -1):
        if messages[i]['role'] == 'assistant':
            last_assistant_idx = i
            break
    
    if last_assistant_idx is not None:
        await db.messages.delete_one({"id": messages[last_assistant_idx]['id']})
        messages = messages[:last_assistant_idx]
    
    # Build API messages (up to but not including the deleted assistant message)
    api_messages = [{"role": m['role'], "content": m['content']} for m in messages]
    
    # Create new assistant message
    assistant_msg_id = str(uuid.uuid4())
    assistant_message = {
        "id": assistant_msg_id,
        "conversation_id": data.conversation_id,
        "role": "assistant",
        "content": "",
        "reasoning_content": None,
        "model_key": data.model_key,
        "created_at": datetime.now(timezone.utc)
    }
    await db.messages.insert_one(assistant_message)
    
    async def generate():
        full_content = ""
        reasoning_content = ""
        
        yield f'data: {json.dumps({"type": "meta", "message_id": assistant_msg_id})}\n\n'
        
        try:
            async for chunk_line in stream_hf_response(model_info['id'], api_messages):
                if chunk_line.startswith('data: '):
                    data_str = chunk_line[6:].strip()
                    if data_str == '[DONE]':
                        yield 'data: [DONE]\n\n'
                        break
                    try:
                        chunk = json.loads(data_str)
                        if 'choices' in chunk and len(chunk['choices']) > 0:
                            choice = chunk['choices'][0]
                            delta = choice.get('delta', {})
                            content = delta.get('content', '')
                            if content:
                                full_content += content
                            rc = delta.get('reasoning_content')
                            if rc:
                                reasoning_content += rc
                            yield f'data: {json.dumps(chunk)}\n\n'
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            logger.error(f"Regenerate streaming error: {e}")
            yield f'data: {json.dumps({"error": str(e)})}\n\n'
        
        await db.messages.update_one(
            {"id": assistant_msg_id},
            {"$set": {
                "content": full_content,
                "reasoning_content": reasoning_content if reasoning_content else None
            }}
        )
    
    return StreamingResponse(
        generate(),
        media_type='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no'
        }
    )

# ==================== FILE UPLOAD ROUTES ====================

@api_router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user)
):
    """Upload a file (image or document)"""
    
    # Validate file size (max 10MB)
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    
    # Validate file type
    allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'application/pdf', 'text/plain']
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"File type not allowed: {file.content_type}")
    
    # Store file in MongoDB GridFS-like approach (base64 for simplicity)
    file_id = str(uuid.uuid4())
    file_doc = {
        "id": file_id,
        "user_id": user['id'],
        "filename": file.filename,
        "content_type": file.content_type,
        "size": len(contents),
        "data": base64.b64encode(contents).decode('utf-8'),
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.files.insert_one(file_doc)
    
    return {
        "id": file_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "size": len(contents)
    }

@api_router.get("/files/{file_id}")
async def get_file(file_id: str, user: dict = Depends(get_current_user)):
    """Get file metadata and data URL"""
    file_doc = await db.files.find_one({"id": file_id, "user_id": user['id']})
    
    if not file_doc:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {
        "id": file_doc['id'],
        "filename": file_doc['filename'],
        "content_type": file_doc['content_type'],
        "size": file_doc['size'],
        "data_url": f"data:{file_doc['content_type']};base64,{file_doc['data']}"
    }

# ==================== HEALTH CHECK ====================

@api_router.get("/")
async def root():
    return {"message": "Nive AI API is running", "version": "1.0.0"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
