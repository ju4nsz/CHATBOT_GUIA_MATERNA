from sqlalchemy import (
    Column, Integer, String, Enum, TIMESTAMP, ForeignKey, Text, Boolean, Date
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import text, func
from app.db.database import Base
import enum

class RolUsuario(str, enum.Enum):
    paciente = "paciente"
    medico = "medico"
    chatbot = "chatbot"

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario = Column(String(50), unique=True, nullable=False)  # seudónimo
    correo = Column(String(150), nullable=False, unique=True)
    rol = Column(Enum(RolUsuario), nullable=False)
    hash_contrasenia = Column(String(200), nullable=True)
    creado_fecha = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    actualizado_fecha = Column(TIMESTAMP, server_default=func.now(), nullable=False, onupdate=func.now())
    activo = Column(Boolean, nullable=False, default=True)

class Paciente(Base):
    __tablename__ = "pacientes"
    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id"), nullable=False, unique=True)
    fecha_nacimiento = Column(Date, nullable=False)
    fecha_ultima_menstruacion = Column(Date, nullable=True)
    semana_gestacional_calculada = Column(Integer, nullable=False)
    antecedentes = Column(Text, nullable=False)
    id_medico = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

class ObservacionPaciente(Base):
    __tablename__ = "observaciones_pacientes"
    id = Column(Integer, primary_key=True, autoincrement=True)
    id_paciente = Column(Integer, ForeignKey("pacientes.id"), nullable=False)
    creado_por = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    observacion = Column(Text, nullable=False)
    creado_fecha = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    actualizado_fecha = Column(TIMESTAMP, server_default=func.now(), nullable=False, onupdate=func.now())

class InteraccionChatbot(Base):
    __tablename__ = "interacciones_chatbot"
    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    rol_origen = Column(String(20), nullable=False)  # 'paciente' | 'medico' | 'bot'
    entrada = Column(Text, nullable=False)
    respuesta = Column(Text, nullable=False)
    meta = Column("metadata", JSONB, server_default=text("'{}'::jsonb"), nullable=False)
    fecha = Column(TIMESTAMP, server_default=func.now(), nullable=False)

class TipoAlerta(Base):
    __tablename__ = "tipos_alerta"
    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(50), nullable=False)
    titulo = Column(String(90), nullable=False)
    descripcion = Column(Text, nullable=False)

class AlertaClinica(Base):
    __tablename__ = "alertas_clinicas"
    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id"), nullable=False)  # ligado a usuario sin PII
    id_tipo_alerta = Column(Integer, ForeignKey("tipos_alerta.id"), nullable=False)
    descripcion = Column(Text, nullable=False)
    generada_por = Column(Enum(RolUsuario), nullable=False)  # 'EM'|'chatbot'|'medico'|'paciente'
    atendida = Column(Boolean, nullable=False, server_default=text('false'))
    atendida_fecha = Column(TIMESTAMP, nullable=True)
    creado_fecha = Column(TIMESTAMP, server_default=func.now(), nullable=False)
