from app.db.models import Paciente
from sqlalchemy.orm import Session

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