from fastapi import HTTPException, status
from datetime import date
from typing import Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.schemas.paciente import PacienteResponse, PacienteRequest
from app.db.models import Paciente, RolUsuario
from app.db.repositories.paciente_repository import PacienteRepository
from app.db.repositories.usuario_repository import UsuarioRepository

def _calc_weeks_from_fum(fum: date) -> int:
    """Semanas gestacionales completas desde FUM."""
    if not fum:
        return 0
    days = (date.today() - fum).days
    return max(0, days // 7)

class PacienteService:
    def __init__(self, db: Session):
        self.db = db
        self.paciente_repo = PacienteRepository(db)
        self.usuario_repo = UsuarioRepository(db)

    def _validar_usuario_y_medico(self, id_usuario: int, id_medico: int) -> Tuple[object, object]:
        usuario = self.usuario_repo.get_usuario_by_id(id_usuario)
        if not usuario:
            raise HTTPException(status_code=404, detail="El usuario no existe.")
        if usuario.rol != RolUsuario.paciente:
            raise HTTPException(status_code=400, detail="El usuario debe tener rol 'paciente'.")

        medico = self.usuario_repo.get_usuario_by_id(id_medico)
        if not medico:
            raise HTTPException(status_code=404, detail="El médico asignado no existe.")
        if medico.rol != RolUsuario.medico:
            raise HTTPException(status_code=400, detail="El usuario médico no tiene rol 'medico'.")
        return usuario, medico

    def crear_paciente(self, request: PacienteRequest) -> PacienteResponse:
        # 1) Conflicto si ya existe
        if self.paciente_repo.get_paciente_by_id_usuario(request.id_usuario):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El usuario ya tiene un paciente registrado."
            )

        # 2) Validaciones de dominio
        self._validar_usuario_y_medico(request.id_usuario, request.id_medico)

        if request.fecha_nacimiento and request.fecha_nacimiento > date.today():
            raise HTTPException(status_code=400, detail="La fecha de nacimiento no puede ser futura.")
        if request.fecha_ultima_menstruacion and request.fecha_ultima_menstruacion > date.today():
            raise HTTPException(status_code=400, detail="La última fecha de menstruación no puede ser en futuro.")

        data = request.model_dump()
        if request.fecha_ultima_menstruacion:
            data["semana_gestacional_calculada"] = _calc_weeks_from_fum(request.fecha_ultima_menstruacion)
        else:
            data["semana_gestacional_calculada"] = max(0, data.get("semana_gestacional_calculada", 0))

        # 4) Crear
        try:
            nuevo_paciente = Paciente(**data)
            nuevo_paciente = self.paciente_repo.create_paciente(nuevo_paciente)

            print(nuevo_paciente)
            return PacienteResponse.model_validate(nuevo_paciente)
        except IntegrityError:
            self.db.rollback()
            # captura violaciones de UNIQUE (id_usuario) por condiciones de carrera
            raise HTTPException(status_code=409, detail="Conflicto: ya existe paciente para este usuario.")
        except SQLAlchemyError:
            self.db.rollback()
            raise HTTPException(status_code=500, detail="Error al crear el paciente.")
        except Exception as e:
            self.db.rollback()
            print(e)
            raise HTTPException(status_code=500, detail="Error al crear el paciente.")

    def list_detalle(self, limit: int | None = 50, offset: int | None = 0):
        return self.paciente_repo.list_pacientes_detalle(limit=limit, offset=offset)