import os
from typing import Tuple
from sqlalchemy.orm import Session
from app.core import guardrails
from app.db.models import InteraccionChatbot, Usuario, RolUsuario
from app.core.services import llm_client

USE_LLM = os.getenv("USE_LLM", "false").lower() == "true"

class ChatService:
    def __init__(self, db: Session):
        self.db = db

    ## Se asegura que el sub (seudónimo) exista como un usuario
    ## Sino existe, lo crea y retorna
    def ensure_user(self, sub: str) -> Usuario:
        user = self.db.query(Usuario).filter(Usuario.usuario == sub).first()
        if not user:
            user = Usuario(usuario=sub, rol=RolUsuario.paciente)
            self.db.add(user); self.db.commit(); self.db.refresh(user)
        return user

    def generate_reply_stub(self, clean_msg: str) -> str:

        # Aquí luego cambiaremos por LlamaIndex/Ollama detrás del flag

        base = (
            "Gracias por tu mensaje. Soy una versión inicial del asistente.\n"
            "Puedo dar información general durante el embarazo, pero solo soy tu guía.\n"
            "¿En qué tema te gustaría orientación (síntomas comunes, controles, hábitos saludables, señales de alarma)?"
        )
        return base

    def generate_reply(self, clean_msg: str) -> str:
        if USE_LLM:
            # LLM con instrucciones
            return llm_client.generate_reply_llm(clean_msg)
            # fallback/stub
        return self.generate_reply_stub(clean_msg)

    def ask(self, sub: str, message: str) -> Tuple[str, dict]:
        user = self.ensure_user(sub)

        # Sanitizar input (oculta información personal)
        clean, pii_meta = guardrails.sanitize_input(message)

        # Generar respuesta con input
        reply = self.generate_reply(clean)

        # Si el chat intenta enviar un diagnóstico/tratamiento se envía un output forzado.
        # TODO: averiguar la forma para que el LLM reciba instrucciones claras de que no debe actuar como un doctor, solo como guía
        reply = guardrails.enforce_output(reply)

        # Metadata inicial.
        meta = {
            "engine": 'llm' if USE_LLM else 'stub',
            "use_llm": USE_LLM,
            **pii_meta
        }

        # Guardar interacción
        self.db.add(InteraccionChatbot(
            id_usuario=user.id,
            rol_origen="paciente",
            entrada=clean,
            respuesta=reply,
            meta=meta
        ))
        self.db.commit()

        return reply, meta
