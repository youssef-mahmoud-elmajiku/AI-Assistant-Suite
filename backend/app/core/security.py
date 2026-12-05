import os
import hmac
import hashlib
import base64
import json
import time
from datetime import datetime, timedelta
from typing import Optional, Any, Union
from app.core.config import settings

# Support python-jose if available, with built-in pure Python fallback to prevent ModuleNotFoundError
try:
    from jose import jwt
    USE_JOSE = True
except ImportError:
    USE_JOSE = False

def get_password_hash(password: str) -> str:
    """Generate secure salted SHA256 password hash."""
    salt = os.urandom(16).hex()
    pwd_hash = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}${pwd_hash}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify plain password against salted hash."""
    try:
        if "$" in hashed_password:
            salt, stored_hash = hashed_password.split("$", 1)
            calculated_hash = hashlib.sha256((salt + plain_password).encode("utf-8")).hexdigest()
            return hmac.compare_digest(stored_hash, calculated_hash)
        return False
    except Exception:
        return False

def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode('utf-8').rstrip('=')

def _b64decode(s: str) -> bytes:
    padding = '=' * (4 - len(s) % 4) if len(s) % 4 else ''
    return base64.urlsafe_b64decode(s + padding)

def create_access_token(subject: Union[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire_dt = datetime.utcnow() + expires_delta
    else:
        expire_dt = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    if USE_JOSE:
        try:
            to_encode = {"exp": expire_dt, "sub": str(subject)}
            return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        except Exception:
            pass

    # Built-in zero-dependency HMAC-SHA256 JWT encoding
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"sub": str(subject), "exp": int(expire_dt.timestamp())}
    
    h_b64 = _b64encode(json.dumps(header, separators=(',', ':')).encode('utf-8'))
    p_b64 = _b64encode(json.dumps(payload, separators=(',', ':')).encode('utf-8'))
    signing_input = f"{h_b64}.{p_b64}".encode('utf-8')
    sig = hmac.new(settings.SECRET_KEY.encode('utf-8'), signing_input, hashlib.sha256).digest()
    s_b64 = _b64encode(sig)
    return f"{h_b64}.{p_b64}.{s_b64}"

def decode_access_token(token: str) -> Optional[dict]:
    if USE_JOSE:
        try:
            return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        except Exception:
            pass
            
    # Built-in zero-dependency HMAC-SHA256 JWT decoding & expiration validation
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        h_b64, p_b64, s_b64 = parts
        signing_input = f"{h_b64}.{p_b64}".encode('utf-8')
        expected_sig = hmac.new(settings.SECRET_KEY.encode('utf-8'), signing_input, hashlib.sha256).digest()
        actual_sig = _b64decode(s_b64)
        if not hmac.compare_digest(expected_sig, actual_sig):
            return None
        payload_data = json.loads(_b64decode(p_b64).decode('utf-8'))
        exp = payload_data.get("exp")
        if exp and int(time.time()) > exp:
            return None
        return payload_data
    except Exception:
        return None
