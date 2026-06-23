from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Form, Request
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
import razorpay
import hmac
import hashlib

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

# Razorpay Configuration
RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID', '')
RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET', '')
razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

# HuggingFace API Configuration
HF_API_URL = "https://4idn-my-lovable-api.hf.space/v1/chat/completions"

# AI Solution Types
SOLUTION_TYPES = {
    "chat": {
        "name": "AI Chat",
        "icon": "message-square",
        "description": "General AI conversation",
        "system_prompt": "You are Nive AI, a helpful, harmless, and honest AI assistant. Provide clear, accurate, and helpful responses."
    },
    "code_generate": {
        "name": "Code Generator",
        "icon": "code",
        "description": "Generate code in any language",
        "system_prompt": "You are an expert programmer. Generate clean, efficient, well-documented code. Always include comments and explain your approach. Support all programming languages."
    },
    "code_debug": {
        "name": "Code Debugger",
        "icon": "bug",
        "description": "Find and fix bugs in code",
        "system_prompt": "You are an expert debugger. Analyze code for bugs, errors, and issues. Explain the problem clearly, show the fix, and provide the corrected code."
    },
    "code_optimize": {
        "name": "Code Optimizer",
        "icon": "zap",
        "description": "Optimize code for performance",
        "system_prompt": "You are a performance optimization expert. Analyze code and suggest optimizations for speed, memory, and efficiency. Provide optimized code with explanations."
    },
    "code_explain": {
        "name": "Code Explainer",
        "icon": "book-open",
        "description": "Explain how code works",
        "system_prompt": "You are a code educator. Explain code clearly, step by step. Break down complex logic, explain algorithms, and help users understand the code thoroughly."
    },
    "code_convert": {
        "name": "Code Converter",
        "icon": "repeat",
        "description": "Convert code between languages",
        "system_prompt": "You are a code translator. Convert code from one programming language to another while maintaining functionality. Explain any language-specific differences."
    },
    "marketing_content": {
        "name": "Content Writer",
        "icon": "pen-tool",
        "description": "Create marketing content",
        "system_prompt": "You are an expert marketing copywriter. Create compelling, engaging content that converts. Write in a persuasive, professional tone optimized for the target audience."
    },
    "marketing_seo": {
        "name": "SEO Optimizer",
        "icon": "search",
        "description": "Optimize content for SEO",
        "system_prompt": "You are an SEO expert. Optimize content for search engines with relevant keywords, meta descriptions, headers, and SEO best practices. Maintain readability."
    },
    "marketing_social": {
        "name": "Social Media",
        "icon": "share-2",
        "description": "Create social media content",
        "system_prompt": "You are a social media marketing expert. Create engaging posts for various platforms (Twitter, LinkedIn, Instagram, Facebook). Include hashtags and CTAs."
    },
    "marketing_email": {
        "name": "Email Marketing",
        "icon": "mail",
        "description": "Create email campaigns",
        "system_prompt": "You are an email marketing expert. Write compelling subject lines, engaging email body content, and effective CTAs. Optimize for open rates and conversions."
    },
    "marketing_ads": {
        "name": "Ad Copy",
        "icon": "megaphone",
        "description": "Create advertising copy",
        "system_prompt": "You are an advertising copywriter. Create compelling ad copy for Google Ads, Facebook Ads, and other platforms. Focus on headlines, descriptions, and CTAs."
    },
    "marketing_brand": {
        "name": "Brand Voice",
        "icon": "mic",
        "description": "Develop brand messaging",
        "system_prompt": "You are a brand strategist. Help develop brand voice, tone, messaging, taglines, and positioning. Create consistent brand communication."
    }
}

# Model Mapping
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

# Pricing Plans (in INR - paise for Razorpay)
PRICING_PLANS = {
    "free": {
        "name": "Free",
        "price": 0,
        "price_display": "₹0",
        "credits": 50,
        "features": ["50 messages/month", "Basic AI chat", "Standard support"]
    },
    "starter": {
        "name": "Starter",
        "price": 29900,
        "price_display": "₹299",
        "credits": 500,
        "features": ["500 messages/month", "All AI tools", "Code solutions", "Priority support"]
    },
    "pro": {
        "name": "Pro",
        "price": 79900,
        "price_display": "₹799",
        "credits": 2000,
        "features": ["2000 messages/month", "All AI tools", "Code + Marketing", "Priority support", "API access"]
    },
    "unlimited": {
        "name": "Unlimited",
        "price": 199900,
        "price_display": "₹1,999",
        "credits": -1,
        "features": ["Unlimited messages", "All AI tools", "Code + Marketing", "24/7 support", "API access", "Custom integrations"]
    }
}

# Credit Packs
CREDIT_PACKS = {
    "small": {"name": "100 Credits", "credits": 100, "price": 9900, "price_display": "₹99"},
    "medium": {"name": "500 Credits", "credits": 500, "price": 39900, "price_display": "₹399", "bonus": "20% bonus"},
    "large": {"name": "1000 Credits", "credits": 1000, "price": 69900, "price_display": "₹699", "bonus": "40% bonus"}
}

# Create the main app
app = FastAPI(title="Nive AI API")
api_router = APIRouter(prefix="/api")
security = HTTPBearer(auto_error=False)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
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

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    model_key: str = "balanced"
    solution_type: str = "chat"
    message: str
    attachments: Optional[List[str]] = None

class RegenerateRequest(BaseModel):
    conversation_id: str
    model_key: str = "balanced"

class ConversationCreate(BaseModel):
    title: Optional[str] = "New Chat"
    solution_type: str = "chat"

class ConversationUpdate(BaseModel):
    title: str

class CreateOrderRequest(BaseModel):
    plan_type: str
    plan_id: str

class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

# ==================== HELPERS ====================

def serialize_doc(doc: dict) -> dict:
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
    except:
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

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register", response_model=TokenResponse)
async def register(data: UserRegister):
    existing = await db.users.find_one({"email": data.email.lower()})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    user = {
        "id": user_id,
        "email": data.email.lower(),
        "password_hash": hash_password(data.password),
        "name": data.name or data.email.split('@')[0],
        "created_at": datetime.now(timezone.utc)
    }
    await db.users.insert_one(user)
    
    # Give free credits
    await db.user_credits.update_one(
        {"user_id": user_id},
        {"$set": {"balance": 50, "updated_at": datetime.now(timezone.utc)}},
        upsert=True
    )
    
    token = create_token(user_id)
    return TokenResponse(
        access_token=token,
        user=UserResponse(id=user_id, email=user['email'], name=user['name'], created_at=user['created_at'])
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(data: UserLogin):
    user = await db.users.find_one({"email": data.email.lower()})
    if not user or not verify_password(data.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_token(user['id'])
    return TokenResponse(
        access_token=token,
        user=UserResponse(id=user['id'], email=user['email'], name=user.get('name'), created_at=user['created_at'])
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(user: dict = Depends(get_current_user)):
    return UserResponse(
        id=user['id'],
        email=user['email'],
        name=user.get('name'),
        created_at=datetime.fromisoformat(user['created_at']) if isinstance(user['created_at'], str) else user['created_at']
    )

# ==================== MODEL & SOLUTION ROUTES ====================

@api_router.get("/models")
async def get_models():
    return {"models": [{"key": k, "name": m["name"], "description": m["description"]} for k, m in MODEL_MAPPING.items()]}

@api_router.get("/solutions")
async def get_solutions():
    """Get available AI solution types"""
    code_solutions = []
    marketing_solutions = []
    chat_solutions = []
    
    for key, sol in SOLUTION_TYPES.items():
        item = {"key": key, "name": sol["name"], "icon": sol["icon"], "description": sol["description"]}
        if key.startswith("code_"):
            code_solutions.append(item)
        elif key.startswith("marketing_"):
            marketing_solutions.append(item)
        else:
            chat_solutions.append(item)
    
    return {
        "chat": chat_solutions,
        "code": code_solutions,
        "marketing": marketing_solutions
    }

# ==================== CONVERSATION ROUTES ====================

@api_router.get("/conversations")
async def get_conversations(user: dict = Depends(get_current_user)):
    conversations = await db.conversations.find({"user_id": user['id']}).sort("updated_at", -1).to_list(100)
    result = []
    for conv in conversations:
        msg_count = await db.messages.count_documents({"conversation_id": conv['id']})
        result.append({
            "id": conv['id'],
            "title": conv['title'],
            "model_key": conv.get('model_key', 'balanced'),
            "solution_type": conv.get('solution_type', 'chat'),
            "created_at": conv['created_at'].isoformat() if isinstance(conv['created_at'], datetime) else conv['created_at'],
            "updated_at": conv['updated_at'].isoformat() if isinstance(conv['updated_at'], datetime) else conv['updated_at'],
            "message_count": msg_count
        })
    return result

@api_router.post("/conversations")
async def create_conversation(data: ConversationCreate, user: dict = Depends(get_current_user)):
    conv_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    conversation = {
        "id": conv_id, "user_id": user['id'], "title": data.title,
        "model_key": "balanced", "solution_type": data.solution_type,
        "created_at": now, "updated_at": now
    }
    await db.conversations.insert_one(conversation)
    return {"id": conv_id, "title": data.title, "solution_type": data.solution_type, "created_at": now.isoformat(), "updated_at": now.isoformat(), "message_count": 0}

@api_router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str, user: dict = Depends(get_current_user)):
    conversation = await db.conversations.find_one({"id": conversation_id, "user_id": user['id']})
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = await db.messages.find({"conversation_id": conversation_id}).sort("created_at", 1).to_list(1000)
    return {"conversation": serialize_doc(conversation), "messages": [serialize_doc(msg) for msg in messages]}

@api_router.patch("/conversations/{conversation_id}")
async def update_conversation(conversation_id: str, data: ConversationUpdate, user: dict = Depends(get_current_user)):
    result = await db.conversations.update_one(
        {"id": conversation_id, "user_id": user['id']},
        {"$set": {"title": data.title, "updated_at": datetime.now(timezone.utc)}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"success": True}

@api_router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, user: dict = Depends(get_current_user)):
    result = await db.conversations.delete_one({"id": conversation_id, "user_id": user['id']})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")
    await db.messages.delete_many({"conversation_id": conversation_id})
    return {"success": True}

# ==================== CHAT ROUTES ====================

async def stream_hf_response(model_id: str, messages: List[dict]):
    payload = {"model": model_id, "messages": messages, "stream": True}
    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream('POST', HF_API_URL, json=payload, headers={"Content-Type": "application/json"}) as response:
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    data_str = line[6:]
                    if data_str == '[DONE]':
                        yield 'data: [DONE]\n\n'
                        break
                    try:
                        chunk = json.loads(data_str)
                        yield f'data: {json.dumps(chunk)}\n\n'
                    except:
                        continue

@api_router.post("/chat/send")
async def send_message(data: ChatRequest, user: dict = Depends(get_current_user)):
    if data.model_key not in MODEL_MAPPING:
        raise HTTPException(status_code=400, detail="Invalid model key")
    
    # Check credits
    user_credits = await db.user_credits.find_one({"user_id": user['id']})
    credits = user_credits.get('balance', 0) if user_credits else 0
    if credits <= 0 and credits != -1:  # -1 means unlimited
        raise HTTPException(status_code=402, detail="Insufficient credits. Please upgrade your plan.")
    
    model_info = MODEL_MAPPING[data.model_key]
    solution_type = data.solution_type if data.solution_type in SOLUTION_TYPES else "chat"
    system_prompt = SOLUTION_TYPES[solution_type]["system_prompt"]
    
    # Get or create conversation
    if data.conversation_id:
        conversation = await db.conversations.find_one({"id": data.conversation_id, "user_id": user['id']})
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conv_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        title = data.message[:50] + "..." if len(data.message) > 50 else data.message
        conversation = {
            "id": conv_id, "user_id": user['id'], "title": title,
            "model_key": data.model_key, "solution_type": solution_type,
            "created_at": now, "updated_at": now
        }
        await db.conversations.insert_one(conversation)
    
    # Save user message
    user_msg_id = str(uuid.uuid4())
    await db.messages.insert_one({
        "id": user_msg_id, "conversation_id": conversation['id'],
        "role": "user", "content": data.message,
        "attachments": data.attachments, "created_at": datetime.now(timezone.utc)
    })
    
    # Build messages with system prompt
    history = await db.messages.find({"conversation_id": conversation['id']}).sort("created_at", 1).to_list(50)
    api_messages = [{"role": "system", "content": system_prompt}]
    for msg in history:
        api_messages.append({"role": msg['role'], "content": msg['content']})
    
    # Create assistant message placeholder
    assistant_msg_id = str(uuid.uuid4())
    await db.messages.insert_one({
        "id": assistant_msg_id, "conversation_id": conversation['id'],
        "role": "assistant", "content": "", "model_key": data.model_key,
        "solution_type": solution_type, "created_at": datetime.now(timezone.utc)
    })
    
    await db.conversations.update_one(
        {"id": conversation['id']},
        {"$set": {"model_key": data.model_key, "solution_type": solution_type, "updated_at": datetime.now(timezone.utc)}}
    )
    
    async def generate():
        full_content = ""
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
                        if 'choices' in chunk and chunk['choices']:
                            content = chunk['choices'][0].get('delta', {}).get('content', '')
                            if content:
                                full_content += content
                            yield f'data: {json.dumps(chunk)}\n\n'
                    except:
                        continue
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f'data: {json.dumps({"error": str(e)})}\n\n'
        
        # Update message and deduct credit
        await db.messages.update_one({"id": assistant_msg_id}, {"$set": {"content": full_content}})
        if credits > 0:  # Don't deduct for unlimited
            await db.user_credits.update_one({"user_id": user['id']}, {"$inc": {"balance": -1}})
    
    return StreamingResponse(generate(), media_type='text/event-stream', headers={'Cache-Control': 'no-cache', 'Connection': 'keep-alive', 'X-Accel-Buffering': 'no'})

@api_router.post("/chat/regenerate")
async def regenerate_response(data: RegenerateRequest, user: dict = Depends(get_current_user)):
    if data.model_key not in MODEL_MAPPING:
        raise HTTPException(status_code=400, detail="Invalid model key")
    
    model_info = MODEL_MAPPING[data.model_key]
    conversation = await db.conversations.find_one({"id": data.conversation_id, "user_id": user['id']})
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    solution_type = conversation.get('solution_type', 'chat')
    system_prompt = SOLUTION_TYPES.get(solution_type, SOLUTION_TYPES['chat'])["system_prompt"]
    
    messages = await db.messages.find({"conversation_id": data.conversation_id}).sort("created_at", 1).to_list(100)
    
    # Remove last assistant message
    for i in range(len(messages) - 1, -1, -1):
        if messages[i]['role'] == 'assistant':
            await db.messages.delete_one({"id": messages[i]['id']})
            messages = messages[:i]
            break
    
    api_messages = [{"role": "system", "content": system_prompt}]
    for m in messages:
        api_messages.append({"role": m['role'], "content": m['content']})
    
    assistant_msg_id = str(uuid.uuid4())
    await db.messages.insert_one({
        "id": assistant_msg_id, "conversation_id": data.conversation_id,
        "role": "assistant", "content": "", "model_key": data.model_key,
        "created_at": datetime.now(timezone.utc)
    })
    
    async def generate():
        full_content = ""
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
                        if 'choices' in chunk and chunk['choices']:
                            content = chunk['choices'][0].get('delta', {}).get('content', '')
                            if content:
                                full_content += content
                            yield f'data: {json.dumps(chunk)}\n\n'
                    except:
                        continue
        except Exception as e:
            yield f'data: {json.dumps({"error": str(e)})}\n\n'
        await db.messages.update_one({"id": assistant_msg_id}, {"$set": {"content": full_content}})
    
    return StreamingResponse(generate(), media_type='text/event-stream', headers={'Cache-Control': 'no-cache', 'Connection': 'keep-alive', 'X-Accel-Buffering': 'no'})

# ==================== FILE UPLOAD ====================

@api_router.post("/upload")
async def upload_file(file: UploadFile = File(...), user: dict = Depends(get_current_user)):
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    
    allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'application/pdf', 'text/plain']
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"File type not allowed")
    
    file_id = str(uuid.uuid4())
    await db.files.insert_one({
        "id": file_id, "user_id": user['id'], "filename": file.filename,
        "content_type": file.content_type, "size": len(contents),
        "data": base64.b64encode(contents).decode('utf-8'),
        "created_at": datetime.now(timezone.utc)
    })
    return {"id": file_id, "filename": file.filename, "content_type": file.content_type, "size": len(contents)}

# ==================== PAYMENT ROUTES ====================

@api_router.get("/")
async def root():
    return {"message": "Nive AI API is running", "version": "2.0.0"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy"}

@api_router.get("/pricing/plans")
async def get_pricing_plans():
    return {
        "plans": [{"id": k, **v} for k, v in PRICING_PLANS.items()],
        "credit_packs": [{"id": k, **v} for k, v in CREDIT_PACKS.items()]
    }

@api_router.get("/user/subscription")
async def get_user_subscription(user: dict = Depends(get_current_user)):
    subscription = await db.subscriptions.find_one({"user_id": user['id'], "status": "active"})
    credits = await db.user_credits.find_one({"user_id": user['id']})
    return {
        "subscription": serialize_doc(subscription) if subscription else None,
        "credits": credits.get('balance', 50) if credits else 50,
        "plan": subscription.get('plan_id', 'free') if subscription else 'free'
    }

@api_router.post("/payment/create-order")
async def create_payment_order(data: CreateOrderRequest, user: dict = Depends(get_current_user)):
    if data.plan_type == 'subscription':
        if data.plan_id not in PRICING_PLANS:
            raise HTTPException(status_code=400, detail="Invalid plan")
        plan = PRICING_PLANS[data.plan_id]
        amount = plan['price']
        description = f"Nive AI {plan['name']} Subscription"
    elif data.plan_type == 'credits':
        if data.plan_id not in CREDIT_PACKS:
            raise HTTPException(status_code=400, detail="Invalid credit pack")
        pack = CREDIT_PACKS[data.plan_id]
        amount = pack['price']
        description = f"Nive AI {pack['name']}"
    else:
        raise HTTPException(status_code=400, detail="Invalid plan type")
    
    if amount == 0:
        return {"free": True, "plan_id": data.plan_id}
    
    try:
        order = razorpay_client.order.create({
            "amount": amount, "currency": "INR",
            "receipt": f"nive_{user['id'][:8]}_{uuid.uuid4().hex[:8]}",
            "notes": {"user_id": user['id'], "plan_type": data.plan_type, "plan_id": data.plan_id}
        })
        await db.orders.insert_one({
            "id": str(uuid.uuid4()), "razorpay_order_id": order['id'],
            "user_id": user['id'], "plan_type": data.plan_type, "plan_id": data.plan_id,
            "amount": amount, "status": "created", "created_at": datetime.now(timezone.utc)
        })
        return {"order_id": order['id'], "amount": amount, "currency": "INR", "key_id": RAZORPAY_KEY_ID, "description": description, "prefill": {"name": user.get('name', ''), "email": user.get('email', '')}}
    except Exception as e:
        logger.error(f"Razorpay order creation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create order: {str(e)}")

@api_router.post("/payment/verify")
async def verify_payment(data: VerifyPaymentRequest, user: dict = Depends(get_current_user)):
    # Verify signature using Razorpay utility
    try:
        razorpay_client.utility.verify_payment_signature({
            'razorpay_order_id': data.razorpay_order_id,
            'razorpay_payment_id': data.razorpay_payment_id,
            'razorpay_signature': data.razorpay_signature
        })
    except Exception as e:
        logger.error(f"Signature verification failed: {e}")
        raise HTTPException(status_code=400, detail="Payment verification failed")
    
    order = await db.orders.find_one({"razorpay_order_id": data.razorpay_order_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order['user_id'] != user['id']:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    await db.orders.update_one(
        {"razorpay_order_id": data.razorpay_order_id},
        {"$set": {"status": "paid", "razorpay_payment_id": data.razorpay_payment_id, "paid_at": datetime.now(timezone.utc)}}
    )
    
    if order['plan_type'] == 'subscription':
        plan = PRICING_PLANS[order['plan_id']]
        await db.subscriptions.update_many({"user_id": user['id'], "status": "active"}, {"$set": {"status": "cancelled"}})
        await db.subscriptions.insert_one({
            "id": str(uuid.uuid4()), "user_id": user['id'], "plan_id": order['plan_id'],
            "status": "active", "credits_per_month": plan['credits'],
            "started_at": datetime.now(timezone.utc), "expires_at": datetime.now(timezone.utc) + timedelta(days=30)
        })
        if plan['credits'] > 0:
            await db.user_credits.update_one({"user_id": user['id']}, {"$set": {"balance": plan['credits']}}, upsert=True)
        elif plan['credits'] == -1:
            await db.user_credits.update_one({"user_id": user['id']}, {"$set": {"balance": -1}}, upsert=True)  # Unlimited
        return {"success": True, "type": "subscription", "plan": plan['name'], "credits": plan['credits']}
    elif order['plan_type'] == 'credits':
        pack = CREDIT_PACKS[order['plan_id']]
        await db.user_credits.update_one({"user_id": user['id']}, {"$inc": {"balance": pack['credits']}}, upsert=True)
        return {"success": True, "type": "credits", "credits_added": pack['credits']}
    
    return {"success": True}

@api_router.post("/payment/activate-free")
async def activate_free_plan(user: dict = Depends(get_current_user)):
    existing = await db.subscriptions.find_one({"user_id": user['id'], "status": "active"})
    if existing:
        return {"success": True, "message": "Already have an active plan"}
    
    await db.subscriptions.insert_one({
        "id": str(uuid.uuid4()), "user_id": user['id'], "plan_id": "free",
        "status": "active", "credits_per_month": 50,
        "started_at": datetime.now(timezone.utc), "expires_at": None
    })
    await db.user_credits.update_one({"user_id": user['id']}, {"$set": {"balance": 50}}, upsert=True)
    return {"success": True, "credits": 50}

# Include router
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
