"""
Agent Routes - Endpoints para agentes individuales y herramientas
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, Optional
from pydantic import BaseModel

from services.orchestrator import orchestrator
from services.agents.financial_agent import FinancialAgent
from services.agents.market_agent import MarketAgent
from services.agents.regulatory_agent import RegulatoryAgent
from services.agents.tasks_agent import TasksAgent
from services.agents.location_agent import LocationAgent
from config import logger

router = APIRouter()


class AgentQueryRequest(BaseModel):
    """Request para consultar agente específico"""
    query: str
    entrepreneur_id: Optional[str] = None


class AgentResponse(BaseModel):
    """Response de agente individual"""
    agent: str
    query: str
    response: str
    tools_used: list = []
    processing_time: float = 0.0
    timestamp: str = ""


# Instancias de agentes (se pueden acceder directamente)
agents = {
    "financial": FinancialAgent(),
    "market": MarketAgent(),
    "regulatory": RegulatoryAgent(),
    "tasks": TasksAgent(),
    "location": LocationAgent()
}


@router.get("/agents")
async def list_agents():
    """Lista todos los agentes disponibles"""
    return {
        "total": len(agents),
        "agents": [
            {
                "name": name,
                "role": getattr(agent, "role", name),
                "available": True
            }
            for name, agent in agents.items()
        ]
    }


@router.get("/agents/{agent_name}")
async def get_agent_info(agent_name: str):
    """Obtiene información de un agente específico"""
    if agent_name not in agents:
        raise HTTPException(
            status_code=404,
            detail=f"Agente '{agent_name}' no encontrado. Agentes disponibles: {', '.join(agents.keys())}"
        )
    
    agent = agents[agent_name]
    
    # Obtener herramientas disponibles
    tools = []
    if hasattr(agent, "tools"):
        tools = list(agent.tools.__dict__.keys()) if hasattr(agent.tools, "__dict__") else []
    elif hasattr(agent, "tools_instance"):
        tools = list(agent.tools_instance.__dict__.keys()) if hasattr(agent.tools_instance, "__dict__") else []
    
    return {
        "name": agent_name,
        "role": getattr(agent, "role", agent_name),
        "system_instruction": getattr(agent, "system_instruction", "N/A"),
        "tools_available": tools,
        "status": "active"
    }


@router.post("/agents/{agent_name}/query")
async def query_agent(agent_name: str, request: AgentQueryRequest):
    """
    Consulta un agente específico directamente
    
    Args:
        agent_name: Nombre del agente (financial, market, regulatory, tasks, location)
        request: Query request
    
    Returns:
        Respuesta del agente
    """
    import time
    from datetime import datetime
    
    if agent_name not in agents:
        raise HTTPException(
            status_code=404,
            detail=f"Agente '{agent_name}' no encontrado. Agentes disponibles: {', '.join(agents.keys())}"
        )
    
    try:
        start_time = time.time()
        logger.info(f"🤖 Consultando agente {agent_name}: {request.query[:50]}...")
        
        agent = agents[agent_name]
        result = await agent.process_query(request.query)
        
        processing_time = time.time() - start_time
        
        # Formatear respuesta
        response = {
            "agent": agent_name,
            "query": request.query,
            "response": result.get("response", result.get("error", "Sin respuesta")),
            "tools_used": result.get("tools_used", []),
            "processing_time": round(processing_time, 2),
            "timestamp": datetime.now().isoformat(),
            "entrepreneur_id": request.entrepreneur_id
        }
        
        if "error" in result:
            response["error"] = result["error"]
        
        logger.info(f"✅ Agente {agent_name} completó en {processing_time:.2f}s")
        
        return response
    
    except Exception as e:
        logger.error(f"❌ Error consultando agente {agent_name}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error consultando agente: {str(e)}"
        )


@router.get("/agents/{agent_name}/status")
async def get_agent_status(agent_name: str):
    """Obtiene estado de un agente específico"""
    if agent_name not in agents:
        raise HTTPException(
            status_code=404,
            detail=f"Agente '{agent_name}' no encontrado"
        )
    
    # Obtener estadísticas del orchestrator
    history = orchestrator.get_conversation_history()
    
    # Contar consultas de este agente
    agent_queries = [
        item for item in history
        if agent_name in item.get("intent", {}).get("agents", [])
    ]
    
    return {
        "agent": agent_name,
        "status": "active",
        "total_queries": len(agent_queries),
        "last_query": agent_queries[-1]["timestamp"] if agent_queries else None,
        "available": True
    }


@router.get("/orchestrator/stats")
async def get_orchestrator_stats():
    """Obtiene estadísticas del orchestrator"""
    history = orchestrator.get_conversation_history()
    
    # Estadísticas por agente
    agent_stats = {}
    for item in history:
        for agent_name in item.get("intent", {}).get("agents", []):
            if agent_name not in agent_stats:
                agent_stats[agent_name] = {
                    "queries": 0,
                    "avg_time": 0,
                    "total_time": 0
                }
            agent_stats[agent_name]["queries"] += 1
            processing_time = item.get("unified_response", {}).get("processing_time", 0)
            agent_stats[agent_name]["total_time"] += processing_time
    
    # Calcular promedios
    for agent_name, stats in agent_stats.items():
        if stats["queries"] > 0:
            stats["avg_time"] = round(stats["total_time"] / stats["queries"], 2)
    
    # Estadísticas por intención
    intent_stats = {}
    for item in history:
        intent = item.get("intent", {}).get("main_intent", "UNKNOWN")
        if intent not in intent_stats:
            intent_stats[intent] = 0
        intent_stats[intent] += 1
    
    return {
        "total_queries": len(history),
        "agents": {
            "total": len(agents),
            "available": list(agents.keys()),
            "statistics": agent_stats
        },
        "intents": intent_stats,
        "last_query": history[-1]["timestamp"] if history else None
    }

