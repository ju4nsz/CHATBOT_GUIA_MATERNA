from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from app.db.models import RolUsuario

class PacienteRequest(BaseModel):
    id_usuario: int
    fecha_nacimiento: date
    fecha_ultima_menstruacion: date
    semana_gestacional_calculada: int
    antecedentes: str
    id_medico: int

class PacienteResponse(PacienteRequest):
    id: int

    class Config:
        from_attributes = True

class PacienteDetalle(BaseModel):
    id_usuario: int
    id_paciente: int
    usuario: str
    correo: EmailStr
    rol_usuario: RolUsuario
    fecha_creacion: datetime
    fecha_nacimiento: date
    ultima_fecha_menstruacion: date | None = None
    semana_embarazo: int
    antecedentes: str
    usuario_medico: str
    correo_medico: EmailStr
