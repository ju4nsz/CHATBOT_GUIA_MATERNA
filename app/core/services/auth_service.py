from uuid import uuid4
from sqlalchemy.orm import Session
from app.db.models import Usuario, RolUsuario
from app.core.utils.utils_auth import create_anon_jwt

def issue_anon_token(db: Session) -> dict:
    sub = f"user-{uuid4().hex[:10]}"
    user = db.query(Usuario).filter(Usuario.usuario == sub).first()
    if not user:
        user = Usuario(usuario=sub, rol=RolUsuario.paciente)
        db.add(user); db.commit(); db.refresh(user)
    token = create_anon_jwt(sub=sub, role="paciente")
    return {"sub": sub, "access_token": token, "token_type": "bearer", "expires_in": 7*24*3600}
