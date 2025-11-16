"""
Consultation Routes - Endpoint principal para consultas
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from schemas.consultation_schema import QueryRequest, QueryResponse
from services.orchestrator import orchestrator
from database.postgres import get_db
from config import logger

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    db: AsyncSession | None = Depends(get_db)
):
    """
    Procesa consulta del usuario con el sistema multi-agente
    
    Args:
        request: Consulta del usuario
        db: Sesión de base de datos (opcional - puede ser None si DB no disponible)
    
    Returns:
        QueryResponse con análisis completo
    """
    try:
        logger.info(f"📩 Nueva consulta recibida: {request.query[:50]}...")
        
        # Procesar con orchestrator (funciona sin DB)
        result = await orchestrator.process_user_query(
            query=request.query,
            entrepreneur_id=request.entrepreneur_id
        )
        
        # Guardar en BD solo si está disponible (opcional)
        if db is not None:
            # await save_consultation_to_db(db, request, result)
            logger.debug("BD disponible pero guardado deshabilitado por ahora")
        else:
            logger.debug("BD no disponible - respuesta sin persistencia")
        
        return result
    
    except Exception as e:
        logger.error(f"❌ Error procesando consulta: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando consulta: {str(e)}"
        )


@router.get("/query/{query_id}")
async def get_query_result(
    query_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Obtiene resultado de una consulta anterior
    
    Args:
        query_id: ID de la consulta
        db: Sesión de base de datos
    
    Returns:
        Resultado de la consulta
    """
    try:
        # Implementar búsqueda en BD
        # result = await get_consultation_from_db(db, query_id)
        
        return {
            "message": "Endpoint para obtener consultas anteriores",
            "query_id": query_id,
            "status": "not_implemented"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=404,
            detail=f"Consulta no encontrada: {str(e)}"
        )


@router.get("/history/{entrepreneur_id}")
async def get_consultation_history(
    entrepreneur_id: str,
    limit: int = 10
):
    """
    Obtiene historial de consultas de un emprendedor
    
    Args:
        entrepreneur_id: ID del emprendedor
        limit: Número máximo de resultados
    
    Returns:
        Lista de consultas anteriores
    """
    try:
        history = orchestrator.get_conversation_history(entrepreneur_id)
        
        # Limitar resultados
        history = history[-limit:] if len(history) > limit else history
        
        return {
            "entrepreneur_id": entrepreneur_id,
            "total": len(history),
            "history": history
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error obteniendo historial: {str(e)}"
        )


