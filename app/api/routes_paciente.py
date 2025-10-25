from fastapi import APIRouter, Depends
from app.schemas.paciente import PacienteRequest, PacienteResponse
from sqlalchemy.orm import Session
from app.core.utils.utils_db import get_db
from app.core.services.paciente_service import PacienteService

router = APIRouter(prefix="/pacientes", tags=["pacientes"])

@router.post("", response_model=PacienteResponse)
def crear_paciente(
    payload: PacienteRequest,
    db: Session = Depends(get_db),
):
    svc = PacienteService(db)
    response = svc.crear_paciente(payload)
    return response