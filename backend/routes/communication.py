"""
Communication Routes - Endpoints para ver comunicación entre agentes
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional

from services.orchestrator import orchestrator
from config import logger

router = APIRouter()


@router.get("/communication/{query_id}")
async def get_agent_communication(query_id: str):
    """
    Obtiene detalles de comunicación entre agentes para una consulta
    
    Args:
        query_id: ID de la consulta (puede ser índice o timestamp)
    
    Returns:
        Detalles de comunicación entre agentes
    """
    history = orchestrator.get_conversation_history()
    
    # Buscar por índice o timestamp
    query_item = None
    
    try:
        # Intentar como índice
        idx = int(query_id)
        if 0 <= idx < len(history):
            query_item = history[idx]
    except ValueError:
        # Buscar por timestamp
        for item in history:
            if item.get("timestamp", "").startswith(query_id):
                query_item = item
                break
    
    if not query_item:
        raise HTTPException(
            status_code=404,
            detail=f"Consulta '{query_id}' no encontrada"
        )
    
    # Extraer información de comunicación
    intent = query_item.get("intent", {})
    agent_responses = query_item.get("responses", {})
    unified_response = query_item.get("unified_response", {})
    
    # Detectar coordinación
    coordination_info = []
    
    if len(intent.get("agents", [])) > 1:
        coordination_info.append({
            "type": "parallel_execution",
            "agents": intent["agents"],
            "message": f"Se activaron {len(intent['agents'])} agentes en paralelo"
        })
    
    # Validaciones cruzadas
    if unified_response.get("conflicts"):
        coordination_info.append({
            "type": "conflict_detection",
            "conflicts": unified_response["conflicts"],
            "message": "Se detectaron conflictos entre agentes"
        })
    
    if unified_response.get("recommendations"):
        coordination_info.append({
            "type": "recommendation_synthesis",
            "recommendations": unified_response["recommendations"],
            "message": "Se sintetizaron recomendaciones de múltiples agentes"
        })
    
    return {
        "query_id": query_id,
        "query": query_item.get("query"),
        "timestamp": query_item.get("timestamp"),
        "intent": {
            "detected": intent.get("main_intent"),
            "confidence": intent.get("confidence", "N/A"),
            "agents_activated": intent.get("agents", [])
        },
        "agents_communication": {
            "total_agents": len(agent_responses),
            "agents_used": list(agent_responses.keys()),
            "responses": {
                agent: {
                    "status": "success" if "error" not in response else "error",
                    "has_response": "response" in response or "error" not in response,
                    "response_length": len(str(response.get("response", "")))
                }
                for agent, response in agent_responses.items()
            }
        },
        "coordination": coordination_info if coordination_info else [{
            "type": "single_agent",
            "message": "Consulta procesada por un solo agente"
        }],
        "result": {
            "processing_time": unified_response.get("processing_time"),
            "recommendations_count": len(unified_response.get("recommendations", [])),
            "next_steps_count": len(unified_response.get("next_steps", []))
        }
    }


@router.get("/communication")
async def list_all_communications(limit: int = 10):
    """Lista todas las comunicaciones entre agentes"""
    history = orchestrator.get_conversation_history()
    
    # Limitar resultados
    recent_history = history[-limit:] if len(history) > limit else history
    
    communications = []
    
    for idx, item in enumerate(recent_history):
        intent = item.get("intent", {})
        agent_responses = item.get("responses", {})
        
        communications.append({
            "index": len(history) - len(recent_history) + idx,
            "query": item.get("query", "")[:100] + "..." if len(item.get("query", "")) > 100 else item.get("query", ""),
            "timestamp": item.get("timestamp"),
            "intent": intent.get("main_intent"),
            "agents_count": len(agent_responses),
            "agents": list(agent_responses.keys()),
            "processing_time": item.get("unified_response", {}).get("processing_time", 0)
        })
    
    return {
        "total": len(history),
        "shown": len(communications),
        "communications": communications
    }


@router.get("/communication/agents/{agent1}/with/{agent2}")
async def get_agents_interaction(agent1: str, agent2: str, limit: int = 5):
    """Obtiene interacciones entre dos agentes específicos"""
    history = orchestrator.get_conversation_history()
    
    interactions = []
    
    for item in history:
        agents_used = item.get("intent", {}).get("agents", [])
        
        if agent1 in agents_used and agent2 in agents_used:
            interactions.append({
                "query": item.get("query"),
                "timestamp": item.get("timestamp"),
                "intent": item.get("intent", {}).get("main_intent"),
                "responses": {
                    agent1: item.get("responses", {}).get(agent1, {}),
                    agent2: item.get("responses", {}).get(agent2, {})
                },
                "coordination": item.get("unified_response", {}).get("recommendations", [])
            })
    
    # Limitar resultados
    interactions = interactions[-limit:] if len(interactions) > limit else interactions
    
    return {
        "agents": [agent1, agent2],
        "total_interactions": len([i for i in history if agent1 in i.get("intent", {}).get("agents", []) and agent2 in i.get("intent", {}).get("agents", [])]),
        "shown": len(interactions),
        "interactions": interactions
    }

