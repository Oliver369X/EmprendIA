"""
KPIs Routes - Endpoints para métricas y KPIs del emprendedor
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database.postgres import get_db
from services.kpi_service import kpi_service
from config import logger

router = APIRouter()


@router.get("/entrepreneurs/{entrepreneur_id}/kpis")
async def get_entrepreneur_kpis(
    entrepreneur_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Obtiene todos los KPIs de un emprendedor
    
    Args:
        entrepreneur_id: ID del emprendedor
        db: Sesión de base de datos
    
    Returns:
        KPIs completos
    """
    if db is None:
        raise HTTPException(
            status_code=503,
            detail="Base de datos no disponible. KPIs requieren PostgreSQL."
        )
    
    try:
        kpis = await kpi_service.calculate_entrepreneur_kpis(entrepreneur_id, db)
        
        logger.info(f"✅ KPIs calculados para {entrepreneur_id}")
        
        return kpis
    
    except Exception as e:
        logger.error(f"❌ Error calculando KPIs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/entrepreneurs/{entrepreneur_id}/kpis/financial")
async def get_financial_kpis(
    entrepreneur_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Obtiene solo KPIs financieros"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        kpis = await kpi_service.calculate_entrepreneur_kpis(entrepreneur_id, db)
        return {
            "entrepreneur_id": entrepreneur_id,
            "financial": kpis.get("financial", {})
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/entrepreneurs/{entrepreneur_id}/kpis/activity")
async def get_activity_kpis(
    entrepreneur_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Obtiene solo KPIs de actividad"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        kpis = await kpi_service.calculate_entrepreneur_kpis(entrepreneur_id, db)
        return {
            "entrepreneur_id": entrepreneur_id,
            "activity": kpis.get("activity", {})
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")



