from sqlalchemy import select, text
from app.db.models import Paciente, Usuario
from sqlalchemy.orm import Session, aliased

class PacienteRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_paciente_by_id_usuario(self, id_usuario: int) -> Paciente | None:
        return self.db.query(Paciente).filter(Paciente.id_usuario == id_usuario).first()

    def create_paciente(self, paciente: Paciente) -> Paciente | None:
        self.db.add(paciente)
        self.db.flush()
        self.db.refresh(paciente)
        self.db.commit()
        return paciente

    def list_pacientes_detalle(self, *, limit: int | None = None, offset: int | None = None):
        Medico = aliased(Usuario, name="um")

        stmt = (
            select(
                Usuario.id.label("id_usuario"),
                Paciente.id.label("id_paciente"),
                Usuario.usuario.label("usuario"),
                Usuario.correo.label("correo"),
                Usuario.rol.label("rol_usuario"),
                Usuario.creado_fecha.label("fecha_creacion"),
                Paciente.fecha_nacimiento.label("fecha_nacimiento"),
                Paciente.fecha_ultima_menstruacion.label("ultima_fecha_menstruacion"),
                Paciente.semana_gestacional_calculada.label("semana_embarazo"),
                Paciente.antecedentes.label("antecedentes"),
                Medico.usuario.label("usuario_medico"),
                Medico.correo.label("correo_medico"),
            )
            .join(Paciente, Paciente.id_usuario == Usuario.id)
            .join(Medico, Medico.id == Paciente.id_medico)
            .order_by(Paciente.id)
        )

        if offset:
            stmt = stmt.offset(offset)
        if limit:
            stmt = stmt.limit(limit)

        rows = self.db.execute(stmt).mappings().all()
        return rows