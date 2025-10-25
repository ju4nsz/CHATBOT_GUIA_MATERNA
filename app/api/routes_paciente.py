from fastapi import APIRouter, Depends, Query
from app.schemas.paciente import PacienteRequest, PacienteResponse, PacienteDetalle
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

@router.get(path ="", response_model=list[PacienteDetalle])
def listar_pacientes(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    svc = PacienteService(db)
    rows = svc.list_detalle(limit=limit, offset=offset)
    return rows