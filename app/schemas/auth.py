from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    correo: EmailStr
    seudonimo: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)

class LoginRequest(BaseModel):
    correo: EmailStr
    password: str

class AuthResponse(BaseModel):
    token: str
