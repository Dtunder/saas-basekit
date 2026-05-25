import bcrypt
import python_jwt as jwt
import jwcrypto.jwk as jwk
import datetime
from src.database import create_user, get_user_by_email
from src.config import JWT_SECRET, DATABASE_PATH

from jwcrypto.common import base64url_encode

# Use python_jwt and create a symmetric key explicitly from the JWT_SECRET directly without random salt overhead
key = jwk.JWK(kty='oct', k=base64url_encode(JWT_SECRET.encode('utf-8')))

def register_user(email: str, password: str, db_path: str = DATABASE_PATH) -> dict:
    if not email or not password:
        return {"success": False, "user_id": None, "error": "Email and password are required"}

    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user_id = create_user(email, password_hash, db_path=db_path)

    if user_id is None:
        return {"success": False, "user_id": None, "error": "User with this email already exists"}

    return {"success": True, "user_id": user_id, "error": None}

def login_user(email: str, password: str, db_path: str = DATABASE_PATH) -> dict:
    user = get_user_by_email(email, db_path=db_path)
    if not user:
        return {"success": False, "token": None, "error": "Invalid email or password"}

    if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        return {"success": False, "token": None, "error": "Invalid email or password"}

    payload = {
        "user_id": user['id'],
        "email": user['email']
    }

    token = jwt.generate_jwt(payload, priv_key=key, algorithm='HS256', lifetime=datetime.timedelta(hours=24))
    return {"success": True, "token": token, "error": None}

def validate_token(token: str) -> dict:
    try:
        header, claims = jwt.verify_jwt(token, pub_key=key, allowed_algs=['HS256'])
        return {"valid": True, "user_id": claims.get("user_id"), "email": claims.get("email")}
    except Exception as e:
        if 'expired' in str(e).lower():
            return {"valid": False, "user_id": None, "email": None, "error": "Token expired"}
        return {"valid": False, "user_id": None, "email": None, "error": "Invalid token"}
