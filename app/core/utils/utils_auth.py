import os, time, jwt, bcrypt
from fastapi import Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.exceptions import HTTPException

SECRET = os.getenv("JWT_SECRET", "secret_dev")
EXP_TIME = int(os.getenv("JWT_EXP_TIME_TOKEN", "3600"))
ALG = "HS256"

def normalize_email(email: str) -> str:
    return (email or "").strip().lower()

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))

def create_jwt(user_id: int, role: str = "paciente") -> str:
    payload = {"sub": str(user_id), "role": role, "exp": int(time.time()) + EXP_TIME}
    return jwt.encode(payload, SECRET, algorithm=ALG)

bearer_scheme = HTTPBearer(auto_error=False)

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
