from pydantic import BaseModel
from datetime import date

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