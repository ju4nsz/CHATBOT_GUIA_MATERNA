from sqlalchemy import (
    Column, Integer, String, Enum, TIMESTAMP, ForeignKey, Text
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import text
from datetime import datetime
from app.db.database import Base
import enum

class RolUsuario(str, enum.Enum):
    paciente = "paciente"
    medico = "medico"

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario = Column(String(50), unique=True, nullable=False)  # seudónimo
    correo = Column(String(250), unique=True, nullable=False)
    rol = Column(Enum(RolUsuario), nullable=False)
    hash_contrasena = Column(String(200), nullable=True)  # opcional
    creado_fecha = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    actualizado_fecha = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)

class InteraccionChatbot(Base):
    __tablename__ = "interacciones_chatbot"
    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    rol_origen = Column(String(20), nullable=False)  # 'paciente' | 'medico' | 'bot'
    entrada = Column(Text, nullable=False)
    respuesta = Column(Text, nullable=False)
    meta = Column("metadata", JSONB, server_default=text("'{}'::jsonb"), nullable=False)
    fecha = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)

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
    descripcion = Column(Text, nullable=True)
    generada_por = Column(String(20), nullable=False)  # 'EM'|'chatbot'|'medico'|'paciente'
    atendida = Column(String(5), nullable=False, default="false")
    atendida_fecha = Column(TIMESTAMP, nullable=True)
    creado_fecha = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
