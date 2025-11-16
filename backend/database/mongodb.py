"""
MongoDB Database Connection
"""
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional

from config import settings, logger

# Cliente MongoDB
mongodb_client: Optional[AsyncIOMotorClient] = None
mongodb_db = None


async def init_mongodb():
    """Inicializar conexión a MongoDB"""
    global mongodb_client, mongodb_db
    
    try:
        mongodb_client = AsyncIOMotorClient(settings.MONGODB_URL)
        mongodb_db = mongodb_client[settings.MONGODB_DB]
        
        # Verificar conexión
        await mongodb_client.admin.command('ping')
        
        logger.info("MongoDB inicializado correctamente")
        
    except Exception as e:
        logger.error(f"Error inicializando MongoDB: {str(e)}")
        raise


async def close_mongodb():
    """Cerrar conexión a MongoDB"""
    global mongodb_client
    
    if mongodb_client:
        mongodb_client.close()
        logger.info("MongoDB conexión cerrada")


def get_mongodb():
    """Obtener instancia de MongoDB"""
    return mongodb_db


# ===================================
# COLECCIONES
# ===================================

def get_documents_collection():
    """Colección de documentos cargados"""
    return mongodb_db.documents


def get_conversations_collection():
    """Colección de conversaciones"""
    return mongodb_db.conversations


def get_embeddings_collection():
    """Colección de embeddings para búsqueda"""
    return mongodb_db.embeddings


