from app.db.models import Usuario
from sqlalchemy.orm import Session

class UsuarioRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_usuario_by_id(self, id: int) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.id == id).first()

    def create_usuario(self, usuario: Usuario) -> Usuario | None:
        self.db.add(usuario)
        self.db.commit()
        return self.db.refresh(usuario)