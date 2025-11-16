"""
Redis Connection para caché y sesiones
"""
import redis.asyncio as redis
from typing import Optional
import json

from config import settings, logger

# Cliente Redis
redis_client: Optional[redis.Redis] = None


async def init_redis():
    """Inicializar conexión a Redis (OPCIONAL - no bloquea si no está disponible)"""
    global redis_client
    
    # Si REDIS_URL no está configurado, no inicializar
    if not settings.REDIS_URL or settings.REDIS_URL == "":
        logger.info("ℹ️ Redis no configurado - funcionando sin caché")
        return
    
    try:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        
        # Verificar conexión
        await redis_client.ping()
        
        logger.info("✅ Redis conectado (caché habilitado)")
        
    except Exception as e:
        logger.warning(f"⚠️ Redis no disponible: {str(e)}")
        logger.info("ℹ️ El sistema funcionará sin caché (no crítico)")
        redis_client = None  # Asegurar que sea None


async def close_redis():
    """Cerrar conexión a Redis"""
    global redis_client
    
    if redis_client:
        await redis_client.close()
        logger.info("Redis conexión cerrada")


def get_redis():
    """Obtener instancia de Redis"""
    return redis_client


# ===================================
# UTILIDADES REDIS
# ===================================

async def cache_set(key: str, value: dict, expire: int = 3600):
    """
    Guardar en caché (opcional - solo si Redis está disponible)
    
    Args:
        key: Clave del caché
        value: Valor a guardar (dict)
        expire: Tiempo de expiración en segundos (default: 1 hora)
    """
    if not redis_client:
        return  # Redis no disponible, ignorar silenciosamente
    
    try:
        await redis_client.setex(
            key,
            expire,
            json.dumps(value, ensure_ascii=False)
        )
    except Exception as e:
        logger.debug(f"Redis no disponible para cache_set: {str(e)}")


async def cache_get(key: str) -> Optional[dict]:
    """
    Obtener de caché (opcional - solo si Redis está disponible)
    
    Args:
        key: Clave del caché
    
    Returns:
        Valor del caché o None si no existe o Redis no disponible
    """
    if not redis_client:
        return None  # Redis no disponible
    
    try:
        value = await redis_client.get(key)
        if value:
            return json.loads(value)
        return None
    except Exception as e:
        logger.debug(f"Redis no disponible para cache_get: {str(e)}")
        return None


async def cache_delete(key: str):
    """Eliminar del caché"""
    try:
        await redis_client.delete(key)
    except Exception as e:
        logger.error(f"Error eliminando de caché: {str(e)}")


async def cache_exists(key: str) -> bool:
    """Verificar si existe en caché"""
    try:
        return await redis_client.exists(key) > 0
    except Exception as e:
        logger.error(f"Error verificando caché: {str(e)}")
        return False


