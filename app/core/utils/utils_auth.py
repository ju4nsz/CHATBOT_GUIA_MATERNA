import os, time, jwt
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext

SECRET = os.getenv("ANON_JWT_SECRET", "change_me_dev_only")
EXP_TIME = int(os.getenv("JWT_EXP_TIME_TOKEN", "3600"))
ALG = "HS256"

bearer_scheme = HTTPBearer(auto_error=False)

pwd_context = CryptContext(
    schemes=["argon2", "bcrypt"],
    deprecated="auto"
)

def create_anon_jwt(sub: str, role: str = "paciente") -> str:
    payload = {"sub": sub, "role": role, "exp": int(time.time()) + EXP_TIME}
    return jwt.encode(payload, SECRET, algorithm=ALG)

def require_any_jwt(
    creds: HTTPAuthorizationCredentials | None = Security(bearer_scheme)
) -> dict:
    if creds is None or creds.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="missing token")
    token = creds.credentials
    try:
        return jwt.decode(token, SECRET, algorithms=[ALG])
    except Exception:
        raise HTTPException(status_code=401, detail="invalid token")

def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)