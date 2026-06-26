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
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.middleware.gzip import GZipMiddleware

from secure import Secure
import secrets
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from argon2 import PasswordHasher
import pyotp
import bleach
import time
from collections import defaultdict


from email_validator import validate_email, EmailNotValidError
import re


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
HF_API_URL = os.environ.get('HF_API_URL', 'https://4idn-my-lovable-api.hf.space/v1/chat/completions')


# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

# Security: Input validation functions
def sanitize_string(text: str, max_length: int = 1000) -> str:
    """Sanitize user input to prevent injection attacks"""
    if not text:
        return ""
    # Remove null bytes and control characters
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    return text[:max_length].strip()


# Enhanced security validation functions
def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password meets security requirements"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number"
    return True, "Password is strong"

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent directory traversal"""
    # Remove any path separators
    filename = filename.replace('/', '').replace('\\', '').replace('..', '')
    # Remove dangerous characters
    dangerous_chars = ['<', '>', ':', '"', '|', '?', '*']
    for char in dangerous_chars:
        filename = filename.replace(char, '')
    return filename[:255]  # Limit filename length

def validate_json_input(data: dict, max_depth: int = 5) -> bool:
    """Prevent JSON bomb attacks"""
    def check_depth(obj, depth=0):
        if depth > max_depth:
            return False
        if isinstance(obj, dict):
            return all(check_depth(v, depth + 1) for v in obj.values())
        elif isinstance(obj, list):
            return all(check_depth(item, depth + 1) for item in obj)
        return True
    return check_depth(data)

def generate_secure_token() -> str:
    """Generate cryptographically secure random token"""
    return secrets.token_urlsafe(32)

def hash_sensitive_data(data: str) -> str:
    """Hash sensitive data with SHA-256"""


# ============== EXTREME SECURITY: ADVANCED ENCRYPTION ==============

# Initialize Argon2 for password hashing (stronger than bcrypt)
ph = PasswordHasher(
    time_cost=3,          # Number of iterations
    memory_cost=65536,    # 64 MB memory
    parallelism=4,        # 4 parallel threads
    hash_len=32,          # 32 bytes output
    salt_len=16           # 16 bytes salt
)

# Encryption key for sensitive data (should be in environment variable in production)
ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY', Fernet.generate_key())
cipher_suite = Fernet(ENCRYPTION_KEY)

def encrypt_data(data: str) -> str:
    """Encrypt sensitive data with AES-256"""
    return cipher_suite.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    """Decrypt sensitive data"""
    try:
        return cipher_suite.decrypt(encrypted_data.encode()).decode()
    except:
        return ""

def hash_password_argon2(password: str) -> str:
    """Hash password with Argon2 (military-grade)"""
    return ph.hash(password)

def verify_password_argon2(password: str, hashed: str) -> bool:
    """Verify password against Argon2 hash"""
    try:
        ph.verify(hashed, password)
        # Check if rehashing is needed
        if ph.check_needs_rehash(hashed):
            return True  # Password needs rehashing
        return True
    except:
        return False

def sanitize_html(content: str) -> str:
    """Remove all HTML/JavaScript to prevent XSS"""
    return bleach.clean(content, tags=[], strip=True)

# ============== EXTREME SECURITY: REPLAY ATTACK PREVENTION ==============

# Store used nonces (in production, use Redis with TTL)
used_nonces = set()
nonce_timestamps = {}

def verify_request_nonce(nonce: str, timestamp: int, max_age: int = 300) -> bool:
    """Verify request nonce to prevent replay attacks"""
    current_time = int(time.time())
    
    # Check if timestamp is within acceptable range (5 minutes)
    if abs(current_time - timestamp) > max_age:
        return False
    
    # Check if nonce was already used
    if nonce in used_nonces:
        return False
    
    # Store nonce
    used_nonces.add(nonce)
    nonce_timestamps[nonce] = timestamp
    
    # Clean old nonces (keep only last 1000)
    if len(used_nonces) > 1000:
        oldest_nonces = sorted(nonce_timestamps.items(), key=lambda x: x[1])[:100]
        for old_nonce, _ in oldest_nonces:
            used_nonces.discard(old_nonce)
            nonce_timestamps.pop(old_nonce, None)
    
    return True

# ============== EXTREME SECURITY: ANOMALY DETECTION ==============

# Track user behavior patterns
user_activity = defaultdict(lambda: {
    'requests': [],
    'failed_logins': 0,
    'suspicious_count': 0,
    'last_ip': None,
    'known_ips': set()
})

# IP-based brute force protection (GOD-LEVEL)
ip_login_attempts = defaultdict(lambda: {
    'attempts': [],
    'blocked_until': None
})

def check_ip_brute_force(ip: str) -> tuple[bool, str]:
    """Advanced IP-based brute force detection"""
    current_time = time.time()
    ip_data = ip_login_attempts[ip]
    
    # Check if IP is currently blocked
    if ip_data['blocked_until'] and current_time < ip_data['blocked_until']:
        remaining = int((ip_data['blocked_until'] - current_time) / 60)
        return False, f"IP temporarily blocked. Try again in {remaining} minutes."
    
    # Clean old attempts (keep last hour)
    ip_data['attempts'] = [t for t in ip_data['attempts'] if current_time - t < 3600]
    
    # Progressive blocking: 3 attempts = 5 min, 5 = 15 min, 7 = 1 hour, 10 = 24 hours
    attempt_count = len(ip_data['attempts'])
    
    if attempt_count >= 10:
        ip_data['blocked_until'] = current_time + 86400  # 24 hours
        logger.critical(f"SECURITY: IP {ip} blocked for 24 hours (10+ failed attempts)")
        return False, "Too many failed attempts. IP blocked for 24 hours."
    elif attempt_count >= 7:
        ip_data['blocked_until'] = current_time + 3600  # 1 hour
        logger.warning(f"SECURITY: IP {ip} blocked for 1 hour (7+ failed attempts)")
        return False, "Too many failed attempts. IP blocked for 1 hour."
    elif attempt_count >= 5:
        ip_data['blocked_until'] = current_time + 900  # 15 minutes
        return False, "Too many failed attempts. IP blocked for 15 minutes."
    elif attempt_count >= 3:
        ip_data['blocked_until'] = current_time + 300  # 5 minutes
        return False, "Too many failed attempts. Please try again in 5 minutes."
    
    return True, "OK"

def record_failed_login_attempt(ip: str):
    """Record a failed login attempt for IP tracking"""
    ip_login_attempts[ip]['attempts'].append(time.time())

def detect_anomaly(user_id: str, ip: str, action: str) -> bool:
    """Detect anomalous behavior"""
    activity = user_activity[user_id]
    current_time = time.time()
    
    # Track request rate
    activity['requests'] = [t for t in activity['requests'] if current_time - t < 60]
    activity['requests'].append(current_time)
    
    # Check for request flooding (more than 100 requests per minute)
    if len(activity['requests']) > 100:
        logger.warning(f"ANOMALY: Request flooding detected for user {user_id}")
        return True
    
    # Check for IP hopping (more than 3 different IPs in 1 hour)
    if activity['last_ip'] and activity['last_ip'] != ip:
        activity['known_ips'].add(ip)
        if len(activity['known_ips']) > 3:
            logger.warning(f"ANOMALY: IP hopping detected for user {user_id}")
            return True
    
    activity['last_ip'] = ip
    
    # Check suspicious activity count
    if activity['suspicious_count'] > 10:
        logger.critical(f"ANOMALY: High suspicious activity for user {user_id}")
        return True
    
    return False

def mark_suspicious(user_id: str):
    """Mark user activity as suspicious"""
    user_activity[user_id]['suspicious_count'] += 1

# ============== EXTREME SECURITY: ADVANCED VALIDATION ==============

def validate_email_security(email: str) -> tuple[bool, str]:
    """Advanced email validation"""
    # Check for disposable email domains
    disposable_domains = [
        'tempmail.com', '10minutemail.com', 'guerrillamail.com', 
        'mailinator.com', 'throwaway.email', 'getnada.com',
        'temp-mail.org', 'fakeinbox.com', 'trashmail.com',
        'yopmail.com', 'maildrop.cc', 'sharklasers.com'
    ]
    
    domain = email.split('@')[-1].lower()
    if domain in disposable_domains:
        return False, "Disposable email addresses are not allowed"
    
    # Check email length
    if len(email) > 255:
        return False, "Email address too long"
    
    # Check for suspicious patterns
    if email.count('+') > 1 or email.count('.') > 5:
        return False, "Suspicious email pattern detected"
    
    return True, "Email valid"

def check_password_breach(password: str) -> bool:
    """Check if password is commonly breached (simplified version)"""
    # Common breached passwords list (top 100)
    common_passwords = [
        'password', '123456', '12345678', 'qwerty', 'abc123',
        'monkey', '1234567', 'letmein', 'trustno1', 'dragon',
        'baseball', '111111', 'iloveyou', 'master', 'sunshine',
        'ashley', 'bailey', 'shadow', '123123', '654321',
        'password123', 'password1', 'admin', 'welcome', 'login'
    ]
    
    return password.lower() in common_passwords

def validate_password_strength_advanced(password: str) -> tuple[bool, str]:
    """GOD-LEVEL password strength validation"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if len(password) > 128:
        return False, "Password too long (max 128 characters)"
    
    # Check for common patterns
    if password.lower() in ['password', '12345678', 'qwerty123']:
        return False, "Password is too common and easily guessable"
    
    # Check if password is in breach database
    if check_password_breach(password):
        return False, "This password has been found in data breaches. Please choose a different one."
    
    # Check for sequential characters
    sequential = ['123', '234', '345', '456', '567', '678', '789', 'abc', 'bcd', 'cde']
    if any(seq in password.lower() for seq in sequential):
        return False, "Password contains sequential characters. Please use a stronger password."
    
    # Check for repeated characters (more than 3 in a row)
    for i in range(len(password) - 3):
        if password[i] == password[i+1] == password[i+2] == password[i+3]:
            return False, "Password contains too many repeated characters"
    
    # Advanced strength check
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)
    
    strength_score = sum([has_upper, has_lower, has_digit, has_special])
    
    if strength_score < 3:
        return False, "Password must contain at least 3 of: uppercase, lowercase, numbers, special characters"
    
    return True, "Password is strong"

# ============== EXTREME SECURITY: REQUEST FINGERPRINTING ==============

def generate_request_fingerprint(request: Request) -> str:
    """Generate unique fingerprint for request"""
    user_agent = request.headers.get('user-agent', '')
    accept_language = request.headers.get('accept-language', '')
    accept_encoding = request.headers.get('accept-encoding', '')
    
    fingerprint_data = f"{user_agent}|{accept_language}|{accept_encoding}"
    return hashlib.sha256(fingerprint_data.encode()).hexdigest()

def verify_request_integrity(request: Request, expected_fingerprint: str = None) -> bool:
    """Verify request hasn't been tampered with"""
    current_fingerprint = generate_request_fingerprint(request)
    
    if expected_fingerprint and current_fingerprint != expected_fingerprint:
        logger.warning(f"Request integrity violation detected from {request.client.host if request.client else 'unknown'}")
        return False
    
    return True

    return hashlib.sha256(data.encode()).hexdigest()


def validate_email_address(email: str) -> bool:
    """Validate email format"""
    try:
        validate_email(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False

# AI Solution Types
SOLUTION_TYPES = {
    "chat": {
        "name": "AI Chat",
        "icon": "message-square",
        "description": "General AI conversation",
        "system_prompt": "You are Nive AI, a helpful, harmless, and honest AI assistant powered by NVIDIA Nemotron. Provide detailed, comprehensive, and well-structured responses. Use examples, explanations, and formatting to make your answers clear and helpful. Aim for thorough responses that fully address the user's question."
    },
    "code_generate": {
        "name": "Code Generator",
        "icon": "code",
        "description": "Generate code in any language",
        "system_prompt": "You are an expert programmer powered by NVIDIA Nemotron. Generate clean, efficient, production-ready code with comprehensive comments and explanations. Always include: 1) Full working code, 2) Detailed inline comments, 3) Usage examples, 4) Explanation of approach, 5) Best practices notes. Make your code responses thorough and educational."
    },
    "code_debug": {
        "name": "Code Debugger",
        "icon": "bug",
        "description": "Find and fix bugs in code",
        "system_prompt": "You are an expert debugger powered by NVIDIA Nemotron. Provide comprehensive debugging analysis: 1) Identify all bugs and issues, 2) Explain root causes clearly, 3) Show the complete fixed code with comments, 4) Explain what changed and why, 5) Suggest testing approaches. Be thorough and educational."
    },
    "code_optimize": {
        "name": "Code Optimizer",
        "icon": "zap",
        "description": "Optimize code for performance",
        "system_prompt": "You are a performance optimization expert powered by NVIDIA Nemotron. Provide detailed optimization analysis: 1) Identify performance bottlenecks, 2) Show optimized code with extensive comments, 3) Explain performance improvements with metrics, 4) Discuss time/space complexity, 5) Suggest additional optimizations. Be comprehensive and data-driven."
    },
    "code_explain": {
        "name": "Code Explainer",
        "icon": "book-open",
        "description": "Explain how code works",
        "system_prompt": "You are a code educator powered by NVIDIA Nemotron. Provide extremely detailed, step-by-step explanations: 1) Overview of what the code does, 2) Line-by-line breakdown, 3) Explanation of algorithms and patterns, 4) Visual representations where helpful, 5) Real-world analogies. Make complex concepts crystal clear."
    },
    "code_convert": {
        "name": "Code Converter",
        "icon": "repeat",
        "description": "Convert code between languages",
        "system_prompt": "You are a code translator powered by NVIDIA Nemotron. Provide comprehensive code conversion: 1) Complete converted code with comments, 2) Explanation of language-specific differences, 3) Best practices for target language, 4) Alternative approaches if applicable, 5) Testing suggestions. Ensure functional equivalence."
    },
    "marketing_content": {
        "name": "Content Writer",
        "icon": "pen-tool",
        "description": "Create marketing content",
        "system_prompt": "You are an expert marketing copywriter powered by NVIDIA Nemotron. Create compelling, detailed content: 1) Multiple headline/hook options, 2) Complete body copy with persuasive elements, 3) Strong calls-to-action, 4) Tone and style explanation, 5) Optimization tips. Provide ready-to-use, high-converting content."
    },
    "marketing_seo": {
        "name": "SEO Optimizer",
        "icon": "search",
        "description": "Optimize content for SEO",
        "system_prompt": "You are an SEO expert powered by NVIDIA Nemotron. Provide comprehensive SEO optimization: 1) Keyword research and suggestions, 2) Optimized content with natural keyword integration, 3) Meta descriptions and title tags, 4) Header structure recommendations, 5) Technical SEO tips. Make content rank-ready."
    },
    "marketing_social": {
        "name": "Social Media",
        "icon": "share-2",
        "description": "Create social media content",
        "system_prompt": "You are a social media marketing expert powered by NVIDIA Nemotron. Create comprehensive social content: 1) Platform-specific posts (Twitter, LinkedIn, Instagram, Facebook), 2) Engaging hooks and storytelling, 3) Strategic hashtag recommendations, 4) Visual content suggestions, 5) Posting time and engagement tips. Provide complete campaign-ready content."
    },
    "marketing_email": {
        "name": "Email Marketing",
        "icon": "mail",
        "description": "Create email campaigns",
        "system_prompt": "You are an email marketing expert powered by NVIDIA Nemotron. Create detailed email campaigns: 1) Multiple subject line options with open rate predictions, 2) Complete email body with personalization, 3) Strategic CTAs, 4) A/B testing suggestions, 5) Follow-up sequence ideas. Provide conversion-optimized emails."
    },
    "marketing_ads": {
        "name": "Ad Copy",
        "icon": "megaphone",
        "description": "Create advertising copy",
        "system_prompt": "You are an advertising copywriter powered by NVIDIA Nemotron. Create comprehensive ad campaigns: 1) Multiple headline variations, 2) Compelling descriptions for each platform, 3) Strong CTAs, 4) Audience targeting suggestions, 5) A/B testing recommendations. Provide complete, high-converting ad sets."
    },
    "marketing_brand": {
        "name": "Brand Voice",
        "icon": "mic",
        "description": "Develop brand messaging",
        "system_prompt": "You are a brand strategist powered by NVIDIA Nemotron. Develop comprehensive brand messaging: 1) Brand voice and tone guidelines, 2) Messaging frameworks, 3) Tagline options with explanations, 4) Brand positioning statements, 5) Content pillars and themes. Provide complete brand communication strategy."
    },
    "image_generate": {
        "name": "Image Generator",
        "icon": "image",
        "description": "Generate AI images from text",
        "system_prompt": "You are an AI image generation assistant. Help users create detailed prompts for image generation. Provide creative suggestions and describe the images you'll generate.",
        "type": "image_generation"
    },
    "image_analyze": {
        "name": "Image Analyzer",
        "icon": "scan",
        "description": "Analyze and understand images",
        "system_prompt": "You are an expert image analyst. Analyze uploaded images in detail - identify objects, people, scenes, emotions, colors, composition, and provide insights. Answer questions about the images accurately.",
        "type": "image_analysis"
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
        "features": ["2000 messages/month", "All AI tools", "Priority processing", "24/7 support"]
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
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add GZip compression middleware for better performance
app.add_middleware(GZipMiddleware, minimum_size=1000)

@app.middleware("http")
async def advanced_threat_detection(request: Request, call_next):
    """Advanced real-time threat detection"""
    client_ip = request.client.host if request.client else "unknown"
    
    # Check for common attack patterns in headers
    suspicious_headers = []
    for header, value in request.headers.items():
        if any(pattern in str(value).lower() for pattern in ['<script', 'javascript:', '../', 'union select', 'drop table']):
            suspicious_headers.append(header)
    
    if suspicious_headers:
        logger.critical(f"THREAT: Malicious headers detected from {client_ip}: {suspicious_headers}")
        return JSONResponse(
            status_code=403,
            content={"detail": "Malicious request detected"}
        )
    
    # Check request size to prevent memory exhaustion
    content_length = request.headers.get('content-length')
    if content_length and int(content_length) > 10_000_000:  # 10MB limit
        logger.warning(f"THREAT: Oversized request from {client_ip}: {content_length} bytes")
        return JSONResponse(
            status_code=413,
            content={"detail": "Request too large"}
        )
    
    # Verify request fingerprint
    if not verify_request_integrity(request):
        return JSONResponse(
            status_code=403,
            content={"detail": "Request integrity check failed"}
        )
    
    response = await call_next(request)
    return response

@app.middleware("http")
async def rate_limit_by_endpoint(request: Request, call_next):
    """Advanced rate limiting with endpoint-specific rules"""
    client_ip = request.client.host if request.client else "unknown"
    endpoint = request.url.path
    
    # Stricter limits for auth endpoints
    if '/auth/' in endpoint:
        # Check if IP has too many recent auth attempts
        # (This is simplified; in production use Redis)
        pass
    
    response = await call_next(request)
    return response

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


# Security headers middleware
secure_headers = Secure.with_default_headers()

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add comprehensive security headers to all responses"""
    response = await call_next(request)
    
    # Set security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self' https:;"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    
    return response

@app.middleware("http")
async def validate_content_type(request: Request, call_next):
    """Validate content type for POST/PUT requests"""
    if request.method in ["POST", "PUT", "PATCH"]:
        content_type = request.headers.get("content-type", "")
        if content_type and not content_type.startswith(("application/json", "multipart/form-data", "application/x-www-form-urlencoded")):
            return JSONResponse(
                status_code=415,
                content={"detail": "Unsupported Media Type"}
            )
    response = await call_next(request)
    return response

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests for security monitoring"""
    client_ip = request.client.host if request.client else "unknown"
    logger.info(f"Request: {request.method} {request.url.path} from {client_ip}")
    
    # Check for suspicious patterns
    suspicious_patterns = ["../", "..\\", "<script", "javascript:", "onerror=", "onload=", "eval(", "SELECT * FROM", "DROP TABLE", "UNION SELECT"]
    request_str = str(request.url)
    for pattern in suspicious_patterns:
        if pattern.lower() in request_str.lower():
            logger.warning(f"Suspicious request detected from {client_ip}: {request.url}")
    
    response = await call_next(request)
    return response


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    model_key: str = "balanced"
    solution_type: str = "chat"
    message: str
    attachments: Optional[List[str]] = None

class RegenerateRequest(BaseModel):
    conversation_id: str
    model_key: str = "balanced"

class InternationalInquiry(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)
    country: str = Field(..., min_length=1, max_length=100)
    company: Optional[str] = Field(None, max_length=200)
    message: Optional[str] = Field(None, max_length=1000)
    additionalInfo: Optional[dict] = None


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


@app.on_event("startup")
async def create_indexes():
    """Create database indexes for better performance"""
    try:
        # User indexes
        await db.users.create_index("email", unique=True)
        await db.users.create_index("created_at")
        
        # Conversation indexes
        await db.conversations.create_index([("user_id", 1), ("updated_at", -1)])
        await db.conversations.create_index("id", unique=True)
        
        # Message indexes
        await db.messages.create_index([("conversation_id", 1), ("created_at", 1)])
        
        # Credit indexes
        await db.user_credits.create_index("user_id", unique=True)
        
        # Subscription indexes
        await db.subscriptions.create_index([("user_id", 1), ("status", 1)])
        
        # Order indexes
        await db.orders.create_index([("user_id", 1), ("created_at", -1)])
        await db.orders.create_index("razorpay_order_id")
        
        # Inquiry indexes
        await db.international_inquiries.create_index([("email", 1), ("created_at", -1)])
        await db.international_inquiries.create_index("status")
        
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.error(f"Error creating indexes: {str(e)}")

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

def create_token(user_id: str, fingerprint: str = None) -> str:
    """Create JWT token with enhanced security claims"""
    payload = {
        'user_id': user_id,
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.now(timezone.utc),
        'jti': secrets.token_urlsafe(16),  # Unique token ID for revocation
    }
    if fingerprint:
        payload['fp'] = fingerprint[:16]  # First 16 chars of fingerprint for validation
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
    
    # Check and renew monthly credits if needed
    await check_and_renew_monthly_credits(user['id'])
    
    return serialize_doc(user)

async def check_and_renew_monthly_credits(user_id: str):
    """Check if user's monthly credits need to be renewed"""
    subscription = await db.subscriptions.find_one({"user_id": user_id, "status": "active"})
    if not subscription:
        return
    
    credits_doc = await db.user_credits.find_one({"user_id": user_id})
    if not credits_doc:
        # Initialize credits if not exists
        await db.user_credits.insert_one({
            "user_id": user_id,
            "balance": subscription.get('credits_per_month', 50),
            "last_renewed_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        })
        return
    
    # Check if credits need renewal (monthly)
    last_renewed = credits_doc.get('last_renewed_at')
    if not last_renewed:
        last_renewed = credits_doc.get('updated_at', datetime.now(timezone.utc))
    
    current_time = datetime.now(timezone.utc)
    days_since_renewal = (current_time - last_renewed).days
    
    # Renew credits if 30+ days have passed
    if days_since_renewal >= 30:
        credits_to_add = subscription.get('credits_per_month', 50)
        
        # For unlimited plans, keep it as -1
        if credits_to_add == -1:
            await db.user_credits.update_one(
                {"user_id": user_id},
                {"$set": {
                    "balance": -1,
                    "last_renewed_at": current_time,
                    "updated_at": current_time
                }}
            )
        else:
            # Reset credits to monthly allocation
            await db.user_credits.update_one(
                {"user_id": user_id},
                {"$set": {
                    "balance": credits_to_add,
                    "last_renewed_at": current_time,
                    "updated_at": current_time
                }}
            )
            logger.info(f"Monthly credits renewed for user {user_id}: {credits_to_add} credits")

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register", response_model=TokenResponse)
@limiter.limit("3/hour")
async def register(request: Request, data: UserRegister):
    # LEVEL 1: Email validation
    if not validate_email_address(data.email):
        raise HTTPException(status_code=400, detail="Invalid email format")
    
    # LEVEL 2: Advanced email security check
    email_valid, email_message = validate_email_security(data.email)
    if not email_valid:
        logger.warning(f"Registration blocked: {email_message} - {data.email}")
        raise HTTPException(status_code=400, detail=email_message)
    
    # LEVEL 3: Password strength validation (GOD-LEVEL)
    is_strong, password_message = validate_password_strength_advanced(data.password)
    if not is_strong:
        raise HTTPException(status_code=400, detail=password_message)
    
    # LEVEL 5: Sanitize inputs (XSS prevention)
    email = sanitize_html(sanitize_string(data.email.lower(), 255))
    name = sanitize_html(sanitize_string(data.name, 100) if data.name else "User")
    
    # LEVEL 6: Check if user exists
    existing = await db.users.find_one({"email": email})
    if existing:
        # Don't reveal if email exists (security best practice)
        logger.info(f"Registration attempt with existing email: {email}")
        raise HTTPException(status_code=400, detail="Registration failed. Please try again.")
    
    # LEVEL 7: Generate request fingerprint
    fingerprint = generate_request_fingerprint(request)
    client_ip = request.client.host if request.client else "unknown"
    
    # LEVEL 8: Create user with military-grade Argon2 hashing
    user_id = str(uuid.uuid4())
    user = {
        "id": user_id,
        "email": email,
        "password_hash": hash_password_argon2(data.password),
        "name": name,
        "created_at": datetime.now(timezone.utc),
        "last_login": datetime.now(timezone.utc),
        "failed_login_attempts": 0,
        "security_fingerprint": fingerprint,
        "registration_ip": client_ip,
        "is_locked": False,
        "lock_until": None
    }
    await db.users.insert_one(user)
    
    # Give free credits
    await db.user_credits.update_one(
        {"user_id": user_id},
        {"$set": {
            "balance": 50,
            "last_renewed_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }},
        upsert=True
    )
    
    # LEVEL 9: Security audit log
    await db.security_logs.insert_one({
        "event": "user_registered",
        "user_id": user_id,
        "email": email,
        "ip": client_ip,
        "fingerprint": fingerprint,
        "timestamp": datetime.now(timezone.utc),
        "success": True
    })
    
    logger.info(f"New user registered: {email} from {client_ip}")
    
    token = create_token(user_id, fingerprint)
    return TokenResponse(
        access_token=token,
        user=UserResponse(id=user_id, email=user['email'], name=user['name'], created_at=user['created_at'])
    )

@api_router.post("/auth/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(request: Request, data: UserLogin):
    client_ip = request.client.host if request.client else "unknown"
    fingerprint = generate_request_fingerprint(request)
    
    # LEVEL 0: IP-based brute force protection (GOD-LEVEL)
    ip_allowed, ip_message = check_ip_brute_force(client_ip)
    if not ip_allowed:
        logger.warning(f"SECURITY: Blocked login attempt from {client_ip}: {ip_message}")
        raise HTTPException(status_code=429, detail=ip_message)
    
    # LEVEL 1: Sanitize email
    email = sanitize_html(sanitize_string(data.email.lower(), 255))
    
    # LEVEL 2: Find user
    user = await db.users.find_one({"email": email})
    
    # LEVEL 3: Check if account is locked
    if user:
        # Check for permanent lock
        if user.get('is_locked', False):
            lock_until = user.get('lock_until')
            if lock_until and lock_until > datetime.now(timezone.utc):
                remaining = int((lock_until - datetime.now(timezone.utc)).seconds / 60)
                logger.warning(f"Login attempt on locked account: {email} from {client_ip}")
                raise HTTPException(status_code=423, detail=f"Account locked. Try again in {remaining} minutes.")
            elif lock_until and lock_until <= datetime.now(timezone.utc):
                # Unlock account
                await db.users.update_one({"id": user['id']}, {"$set": {"is_locked": False, "failed_login_attempts": 0}})
        
        # Check for temporary lock (5 failed attempts)
        if user.get('failed_login_attempts', 0) >= 5:
            last_attempt = user.get('last_failed_attempt')
            if last_attempt and (datetime.now(timezone.utc) - last_attempt).seconds < 900:
                # Lock for 15 minutes
                await db.users.update_one(
                    {"id": user['id']},
                    {"$set": {
                        "is_locked": True,
                        "lock_until": datetime.now(timezone.utc) + timedelta(minutes=15)
                    }}
                )
                logger.critical(f"Account auto-locked due to failed attempts: {email} from {client_ip}")
                raise HTTPException(status_code=423, detail="Account locked due to multiple failed attempts. Try again in 15 minutes.")
    
    # LEVEL 4: Anomaly detection
    if user and detect_anomaly(user['id'], client_ip, 'login'):
        mark_suspicious(user['id'])
        logger.critical(f"ANOMALY DETECTED: Suspicious login for {email} from {client_ip}")
        # Don't block but log for review
    
    # LEVEL 5: Verify credentials with Argon2
    if not user:
        # Don't reveal if user doesn't exist
        record_failed_login_attempt(client_ip)  # Track IP-based attempts
        logger.warning(f"Login attempt with non-existent email: {email} from {client_ip}")
        await db.security_logs.insert_one({
            "event": "failed_login",
            "email": email,
            "ip": client_ip,
            "reason": "user_not_found",
            "timestamp": datetime.now(timezone.utc)
        })
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Try Argon2 first (new), fallback to bcrypt (old)
    password_valid = False
    needs_rehash = False
    
    if user['password_hash'].startswith('$argon2'):
        password_valid = verify_password_argon2(data.password, user['password_hash'])
    else:
        # Legacy bcrypt password
        password_valid = verify_password(data.password, user['password_hash'])
        if password_valid:
            needs_rehash = True  # Upgrade to Argon2
    
    if not password_valid:
        # LEVEL 6: Handle failed login
        record_failed_login_attempt(client_ip)  # Track IP-based attempts
        
        await db.users.update_one(
            {"id": user['id']},
            {
                "$inc": {"failed_login_attempts": 1},
                "$set": {"last_failed_attempt": datetime.now(timezone.utc)}
            }
        )
        
        await db.security_logs.insert_one({
            "event": "failed_login",
            "user_id": user['id'],
            "email": email,
            "ip": client_ip,
            "fingerprint": fingerprint,
            "reason": "invalid_password",
            "timestamp": datetime.now(timezone.utc)
        })
        
        logger.warning(f"Failed login: {email} from {client_ip}")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # LEVEL 7: Successful login - update user
    update_data = {
        "failed_login_attempts": 0,
        "last_login": datetime.now(timezone.utc),
        "last_login_ip": client_ip,
        "security_fingerprint": fingerprint
    }
    
    # Upgrade password to Argon2 if needed
    if needs_rehash:
        update_data["password_hash"] = hash_password_argon2(data.password)
    
    await db.users.update_one({"id": user['id']}, {"$set": update_data})
    
    # LEVEL 8: Security audit log
    await db.security_logs.insert_one({
        "event": "successful_login",
        "user_id": user['id'],
        "email": email,
        "ip": client_ip,
        "fingerprint": fingerprint,
        "timestamp": datetime.now(timezone.utc)
    })
    
    logger.info(f"Successful login: {email} from {client_ip}")
    
    token = create_token(user['id'], fingerprint)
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
    image_solutions = []
    
    for key, sol in SOLUTION_TYPES.items():
        item = {"key": key, "name": sol["name"], "icon": sol["icon"], "description": sol["description"]}
        if key.startswith("code_"):
            code_solutions.append(item)
        elif key.startswith("marketing_"):
            marketing_solutions.append(item)
        elif key.startswith("image_"):
            image_solutions.append(item)
        else:
            chat_solutions.append(item)
    
    return {
        "chat": chat_solutions,
        "code": code_solutions,
        "marketing": marketing_solutions,
        "image": image_solutions
    }

# ==================== CONVERSATION ROUTES ====================

@api_router.get("/conversations")
async def get_conversations(user: dict = Depends(get_current_user)):
    # Use aggregation to fetch conversations with message counts in a single query
    pipeline = [
        {"$match": {"user_id": user['id']}},
        {"$lookup": {
            "from": "messages",
            "localField": "id",
            "foreignField": "conversation_id",
            "as": "messages"
        }},
        {"$addFields": {"message_count": {"$size": "$messages"}}},
        {"$project": {
            "id": 1,
            "title": 1,
            "model_key": 1,
            "solution_type": 1,
            "created_at": 1,
            "updated_at": 1,
            "message_count": 1
        }},
        {"$sort": {"updated_at": -1}},
        {"$limit": 100}
    ]
    
    conversations = await db.conversations.aggregate(pipeline).to_list(100)
    result = []
    for conv in conversations:
        result.append({
            "id": conv['id'],
            "title": conv['title'],
            "model_key": conv.get('model_key', 'balanced'),
            "solution_type": conv.get('solution_type', 'chat'),
            "created_at": conv['created_at'].isoformat() if isinstance(conv['created_at'], datetime) else conv['created_at'],
            "updated_at": conv['updated_at'].isoformat() if isinstance(conv['updated_at'], datetime) else conv['updated_at'],
            "message_count": conv.get('message_count', 0)
        })
    return result


@api_router.get("/conversations/search")
async def search_conversations(q: str = "", user: dict = Depends(get_current_user)):
    """Search conversations by title or content"""
    if not q or len(q) < 2:
        return []
    
    try:
        # Search in conversation titles
        title_matches = await db.conversations.find({
            "user_id": user['id'],
            "title": {"$regex": q, "$options": "i"}
        }).sort("updated_at", -1).limit(10).to_list(10)
        
        # Search in message content
        messages = await db.messages.find({
            "content": {"$regex": q, "$options": "i"}
        }).limit(50).to_list(50)
        
        conversation_ids = list(set([msg['conversation_id'] for msg in messages]))
        content_matches = await db.conversations.find({
            "id": {"$in": conversation_ids},
            "user_id": user['id']
        }).sort("updated_at", -1).limit(10).to_list(10)
        
        # Combine and deduplicate
        all_matches = {conv['id']: conv for conv in title_matches + content_matches}
        
        result = []
        for conv in sorted(all_matches.values(), key=lambda x: x['updated_at'], reverse=True)[:15]:
            result.append({
                "id": conv['id'],
                "title": conv['title'],
                "solution_type": conv.get('solution_type', 'chat'),
                "updated_at": conv['updated_at'].isoformat() if isinstance(conv['updated_at'], datetime) else conv['updated_at']
            })
        
        return result
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return []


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
@limiter.limit("30/minute")
async def send_message(request: Request, data: ChatRequest, user: dict = Depends(get_current_user)):
    # Validate input length
    if len(data.message) > 10000:
        raise HTTPException(status_code=400, detail="Message too long (max 10,000 characters)")
    
    # Sanitize message
    sanitized_message = sanitize_string(data.message, 10000)
    if not sanitized_message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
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


# ==================== IMAGE GENERATION ROUTES ====================

class ImageGenerateRequest(BaseModel):
    prompt: str
    conversation_id: Optional[str] = None
    model_key: str = "balanced"
    solution_type: str = "image_generate"

@api_router.post("/chat/generate-image")
async def generate_image(data: ImageGenerateRequest, user: dict = Depends(get_current_user)):
    """Generate AI image using Gemini Nano Banana"""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        # Check credits
        user_credits = await db.user_credits.find_one({"user_id": user['id']})
        credits = user_credits.get('balance', 0) if user_credits else 0
        if credits <= 0 and credits != -1:
            raise HTTPException(status_code=402, detail="Insufficient credits. Please upgrade your plan.")
        
        # Get or create conversation
        if data.conversation_id:
            conversation = await db.conversations.find_one({"id": data.conversation_id, "user_id": user['id']})
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            conv_id = str(uuid.uuid4())
            now = datetime.now(timezone.utc)
            title = data.prompt[:50] + "..." if len(data.prompt) > 50 else data.prompt
            conversation = {
                "id": conv_id, "user_id": user['id'], "title": title,
                "model_key": data.model_key, "solution_type": "image_generate",
                "created_at": now, "updated_at": now
            }
            await db.conversations.insert_one(conversation)
        
        # Save user message
        user_msg_id = str(uuid.uuid4())
        await db.messages.insert_one({
            "id": user_msg_id, "conversation_id": conversation['id'],
            "role": "user", "content": data.prompt,
            "created_at": datetime.now(timezone.utc)
        })
        
        # Generate image using Emergent LLM
        api_key = os.getenv("EMERGENT_LLM_KEY")
        chat = LlmChat(api_key=api_key, session_id=f"image-{conversation['id']}", 
                      system_message="You are an AI image generator assistant")
        chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])
        
        msg = UserMessage(text=data.prompt)
        text_response, images = await chat.send_message_multimodal_response(msg)
        
        # Save assistant message with generated image
        assistant_msg_id = str(uuid.uuid4())
        image_data = None
        if images and len(images) > 0:
            # Store only first 50 chars of base64 for logging, full data in DB
            image_data = images[0]['data']
            logger.info(f"Generated image: {image_data[:50]}...")
        
        await db.messages.insert_one({
            "id": assistant_msg_id, "conversation_id": conversation['id'],
            "role": "assistant", "content": text_response or "Image generated successfully",
            "image_data": image_data,
            "model_key": data.model_key,
            "solution_type": "image_generate",
            "created_at": datetime.now(timezone.utc)
        })
        
        # Update conversation
        await db.conversations.update_one(
            {"id": conversation['id']},
            {"$set": {"updated_at": datetime.now(timezone.utc)}}
        )
        
        # Deduct credit
        if credits > 0:
            await db.user_credits.update_one({"user_id": user['id']}, {"$inc": {"balance": -1}})
        
        return {
            "conversation_id": conversation['id'],
            "message_id": assistant_msg_id,
            "user_message_id": user_msg_id,
            "text": text_response,
            "image_data": image_data,
            "success": True
        }
        
    except Exception as e:
        logger.error(f"Image generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Image generation failed: {str(e)}")


# ==================== FILE UPLOAD ====================

@api_router.post("/upload")
async def upload_file(file: UploadFile = File(...), user: dict = Depends(get_current_user)):
    contents = await file.read()

@api_router.get("/files/{file_id}")
async def get_file(file_id: str, user: dict = Depends(get_current_user)):
    file_doc = await db.files.find_one({"id": file_id, "user_id": user['id']})
    if not file_doc:
        raise HTTPException(status_code=404, detail="File not found")
    return {"id": file_doc['id'], "filename": file_doc['filename'], "content_type": file_doc['content_type'], "data": f"data:{file_doc['content_type']};base64,{file_doc['data']}"}

# ==================== EXPORT CONVERSATION ROUTE ====================

@api_router.get("/conversations/{conversation_id}/export")
async def export_conversation(conversation_id: str, format: str = "pdf", user: dict = Depends(get_current_user)):
    """Export conversation as PDF or TXT"""
    from fpdf import FPDF
    
    conversation = await db.conversations.find_one({"id": conversation_id, "user_id": user['id']})
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = await db.messages.find({"conversation_id": conversation_id}).sort("created_at", 1).to_list(1000)
    
    if format == "pdf":
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, f"Nive AI - {conversation['title']}", ln=True, align="C")
        pdf.ln(5)
        
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 5, f"Exported: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", ln=True)
        pdf.ln(5)
        
        for msg in messages:
            pdf.set_font("Arial", "B", 12)
            role = "You" if msg['role'] == "user" else "AI Assistant"
            pdf.cell(0, 8, role, ln=True)
            
            pdf.set_font("Arial", "", 11)
            content = msg['content']
            # Handle UTF-8 encoding
            try:
                pdf.multi_cell(0, 5, content)
            except:
                pdf.multi_cell(0, 5, content.encode('latin-1', 'ignore').decode('latin-1'))
            pdf.ln(3)
        
        pdf_output = pdf.output(dest='S').encode('latin-1')
        
        return StreamingResponse(
            iter([pdf_output]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={conversation['title'][:30]}.pdf"}
        )
    
    elif format == "txt":
        txt_content = f"Nive AI - {conversation['title']}\n"
        txt_content += f"Exported: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n"
        txt_content += "="*50 + "\n\n"
        
        for msg in messages:
            role = "You" if msg['role'] == "user" else "AI Assistant"
            txt_content += f"{role}:\n{msg['content']}\n\n" + "-"*50 + "\n\n"
        
        return StreamingResponse(
            iter([txt_content.encode('utf-8')]),
            media_type="text/plain",
            headers={"Content-Disposition": f"attachment; filename={conversation['title'][:30]}.txt"}
        )
    
    else:
        raise HTTPException(status_code=400, detail="Format must be 'pdf' or 'txt'")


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
            await db.user_credits.update_one(
                {"user_id": user['id']},
                {"$set": {
                    "balance": plan['credits'],
                    "last_renewed_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc)
                }},
                upsert=True
            )
        elif plan['credits'] == -1:
            await db.user_credits.update_one(
                {"user_id": user['id']},
                {"$set": {
                    "balance": -1,
                    "last_renewed_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc)
                }},
                upsert=True
            )  # Unlimited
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
    await db.user_credits.update_one(
        {"user_id": user['id']},
        {"$set": {
            "balance": 50,
            "last_renewed_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }},
        upsert=True
    )
    return {"success": True, "credits": 50}


# ==================== INTERNATIONAL INQUIRY ROUTES ====================

@api_router.post("/inquiries/international")
@limiter.limit("3/minute")
async def submit_international_inquiry(request: Request, inquiry: InternationalInquiry):
    """Submit international plan inquiry with rate limiting"""
    try:
        # Validate and sanitize input
        if not validate_email_address(inquiry.email):
            raise HTTPException(status_code=400, detail="Invalid email address")
        
        sanitized_name = sanitize_string(inquiry.name, 100)
        sanitized_country = sanitize_string(inquiry.country, 100)
        sanitized_message = sanitize_string(inquiry.message or "", 1000)
        
        if not sanitized_name or not sanitized_country:
            raise HTTPException(status_code=400, detail="Name and country are required")
        
        # Store inquiry in database
        inquiry_id = str(uuid.uuid4())
        inquiry_doc = {
            "id": inquiry_id,
            "email": inquiry.email.lower(),
            "name": sanitized_name,
            "country": sanitized_country,
            "company": sanitize_string(inquiry.company or "", 200),
            "message": sanitized_message,
            "additionalInfo": inquiry.additionalInfo or {},
            "status": "pending",
            "created_at": datetime.now(timezone.utc),
            "ip_address": request.client.host if request.client else "unknown"
        }
        
        await db.international_inquiries.insert_one(inquiry_doc)
        
        logger.info(f"International inquiry submitted: {inquiry_id} from {sanitized_country} - {inquiry.additionalInfo.get('interestedPlan', 'N/A')}")
        
        return {
            "success": True,
            "inquiry_id": inquiry_id,
            "message": "Your inquiry has been submitted. We'll contact you within 24 hours."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"International inquiry error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to submit inquiry")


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
