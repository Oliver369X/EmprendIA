"""
Authentication Routes
"""
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

from schemas.user_schema import UserCreate, UserLogin, Token, UserResponse
from database.postgres import get_db
from config import settings, logger

router = APIRouter()

# Configuración de seguridad
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hashea contraseña"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica contraseña"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """Crea JWT token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return encoded_jwt


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession | None = Depends(get_db)
):
    """
    Registra nuevo usuario
    
    Args:
        user_data: Datos del usuario
        db: Sesión de base de datos (opcional)
    
    Returns:
        Confirmación de registro
    """
    try:
        logger.info(f"📝 Nuevo registro: {user_data.phone}")
        
        # Si DB está disponible, guardar usuario
        if db is not None:
            # TODO: Verificar si usuario ya existe
            # TODO: Crear usuario en BD
            # TODO: Enviar verificación por SMS/WhatsApp
            pass
        
        # Retornar respuesta simple (sin validar UserResponse completo)
        return {
            "message": "Usuario registrado exitosamente",
            "phone": user_data.phone,
            "status": "pending_verification",
            "requires_db": db is None
        }
    
    except Exception as e:
        logger.error(f"Error en registro: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Error en registro: {str(e)}"
        )


@router.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Login de usuario
    
    Args:
        credentials: Credenciales (phone + password)
        db: Sesión de base de datos
    
    Returns:
        JWT Token
    """
    try:
        logger.info(f"🔐 Login attempt: {credentials.phone}")
        
        # TODO: Buscar usuario en BD
        # TODO: Verificar contraseña
        # TODO: Actualizar last_login
        
        # Por ahora, retornar token de prueba
        access_token = create_access_token(
            data={"sub": credentials.phone}
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
    
    except Exception as e:
        logger.error(f"Error en login: {str(e)}")
        raise HTTPException(
            status_code=401,
            detail="Credenciales inválidas"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    # TODO: Agregar dependency para obtener usuario desde token
    db: AsyncSession = Depends(get_db)
):
    """
    Obtiene información del usuario actual
    
    Returns:
        Datos del usuario
    """
    return {
        "message": "Endpoint para obtener usuario actual",
        "status": "not_implemented"
    }


