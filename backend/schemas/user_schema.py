"""
User Schemas
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class UserBase(BaseModel):
    """Schema base de usuario"""
    phone: str = Field(..., description="Número de teléfono con código de país")
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema para crear usuario"""
    password: str = Field(..., min_length=6, description="Contraseña mínimo 6 caracteres")


class UserLogin(BaseModel):
    """Schema para login"""
    phone: str
    password: str


class UserResponse(UserBase):
    """Schema de respuesta de usuario"""
    id: UUID
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema de token JWT"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Datos del token"""
    user_id: Optional[UUID] = None
    phone: Optional[str] = None


