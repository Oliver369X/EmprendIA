"""
Health Check Routes
"""
from fastapi import APIRouter
from datetime import datetime

from services.orchestrator import orchestrator
from config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    Verifica el estado del sistema
    
    Returns:
        Dict con estado de salud del sistema
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "environment": settings.ENVIRONMENT,
        "version": "1.0.0",
        "services": {
            "orchestrator": "active",
            "agents": {
                "financial": "active",
                "market": "active",
                "regulatory": "active",
                "tasks": "active",
                "location": "active"
            },
            "gemini_api": "configured" if settings.GEMINI_API_KEY else "not_configured",
            "whatsapp": "configured" if settings.WHAPI_TOKEN else "not_configured"
        }
    }


@router.get("/agents/status")
async def agents_status():
    """
    Estado de los agentes
    
    Returns:
        Dict con información de agentes
    """
    return {
        "total_agents": 5,
        "agents": [
            {
                "name": "Financial Agent",
                "role": "Asesor Financiero",
                "status": "active",
                "capabilities": ["presupuestos", "microcréditos", "impuestos"]
            },
            {
                "name": "Market Agent",
                "role": "Analista de Mercado",
                "status": "active",
                "capabilities": ["precios", "competencia", "demanda"]
            },
            {
                "name": "Regulatory Agent",
                "role": "Asesor Legal",
                "status": "active",
                "capabilities": ["formalización", "permisos", "compliance"]
            },
            {
                "name": "Tasks Agent",
                "role": "Gestor de Tareas",
                "status": "active",
                "capabilities": ["tareas", "inventario", "recordatorios"]
            },
            {
                "name": "Location Agent",
                "role": "Asesor de Ubicación",
                "status": "active",
                "capabilities": ["zonas comerciales", "ferias", "networking"]
            }
        ]
    }


