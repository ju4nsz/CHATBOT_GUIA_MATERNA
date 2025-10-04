from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.utils.utils_db import get_db
from app.core.utils.utils_auth import (
    hash_password, verify_password, create_jwt, normalize_email
)
from app.db.models import Usuario, RolUsuario
from app.schemas.auth import RegisterRequest, LoginRequest, AuthResponse
from app.core.services.auth_service import issue_anon_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    correo = normalize_email(payload.correo)

    if db.query(Usuario).filter(Usuario.correo == correo).first():
        raise HTTPException(status_code=400, detail="El correo ya está registrado.")

    if db.query(Usuario).filter(Usuario.usuario == payload.seudonimo).first():
        raise HTTPException(status_code=400, detail="El seudónimo ya está en uso.")

    user = Usuario(
        correo=correo,
        usuario=payload.seudonimo,
        rol=RolUsuario.paciente,
        hash_contrasena=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_jwt(user.id, role=user.rol.value)
    return AuthResponse(token=token)

@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    correo = normalize_email(payload.correo)
    user = db.query(Usuario).filter(Usuario.correo == correo).first()
    if not user or not user.hash_contrasena or not verify_password(payload.password, user.hash_contrasena):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    token = create_jwt(user.id, role=user.rol.value)
    return AuthResponse(token=token)


@router.post("/anon", include_in_schema=False)
def auth_anon(db: Session = Depends(get_db)):
    return issue_anon_token(db)
