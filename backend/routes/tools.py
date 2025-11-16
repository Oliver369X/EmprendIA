"""
Tools Routes - Endpoints para usar herramientas específicas
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, Optional
from pydantic import BaseModel

from services.tools.financial_tools import FinancialTools
from services.tools.market_tools import MarketTools
from services.tools.regulatory_tools import RegulatoryTools
from services.tools.tasks_tools import TasksTools
from services.tools.location_tools import LocationTools
from config import logger

router = APIRouter()


class ToolRequest(BaseModel):
    """Request genérico para herramientas"""
    params: Dict[str, Any] = {}


# Instancias de herramientas
tools_categories = {
    "financial": FinancialTools(),
    "market": MarketTools(),
    "regulatory": RegulatoryTools(),
    "tasks": TasksTools(),
    "location": LocationTools()
}


@router.get("/tools")
async def list_tools():
    """Lista todas las herramientas disponibles"""
    all_tools = {}
    
    for category, tools_instance in tools_categories.items():
        # Obtener métodos públicos (que no empiezan con _)
        methods = [
            method for method in dir(tools_instance)
            if not method.startswith("_") and callable(getattr(tools_instance, method))
        ]
        all_tools[category] = methods
    
    return {
        "categories": list(tools_categories.keys()),
        "tools": all_tools,
        "total": sum(len(tools) for tools in all_tools.values())
    }


@router.get("/tools/{category}")
async def list_category_tools(category: str):
    """Lista herramientas de una categoría específica"""
    if category not in tools_categories:
        raise HTTPException(
            status_code=404,
            detail=f"Categoría '{category}' no encontrada. Categorías disponibles: {', '.join(tools_categories.keys())}"
        )
    
    tools_instance = tools_categories[category]
    methods = [
        {
            "name": method,
            "doc": getattr(getattr(tools_instance, method), "__doc__", "Sin documentación")
        }
        for method in dir(tools_instance)
        if not method.startswith("_") and callable(getattr(tools_instance, method))
    ]
    
    return {
        "category": category,
        "tools": methods,
        "total": len(methods)
    }


@router.post("/tools/{category}/{tool_name}")
async def use_tool(
    category: str,
    tool_name: str,
    request: ToolRequest
):
    """
    Usa una herramienta específica
    
    Args:
        category: Categoría (financial, market, regulatory, tasks, location)
        tool_name: Nombre de la herramienta
        request: Parámetros para la herramienta
    
    Returns:
        Resultado de la herramienta
    """
    import time
    
    if category not in tools_categories:
        raise HTTPException(
            status_code=404,
            detail=f"Categoría '{category}' no encontrada"
        )
    
    tools_instance = tools_categories[category]
    
    if not hasattr(tools_instance, tool_name):
        raise HTTPException(
            status_code=404,
            detail=f"Herramienta '{tool_name}' no encontrada en categoría '{category}'"
        )
    
    tool_func = getattr(tools_instance, tool_name)
    
    if not callable(tool_func):
        raise HTTPException(
            status_code=400,
            detail=f"'{tool_name}' no es una función invocable"
        )
    
    try:
        start_time = time.time()
        logger.info(f"🔧 Usando herramienta {category}.{tool_name} con params: {request.params}")
        
        # Invocar herramienta con parámetros
        result = tool_func(**request.params)
        
        processing_time = time.time() - start_time
        
        return {
            "tool": f"{category}.{tool_name}",
            "params": request.params,
            "result": result,
            "processing_time": round(processing_time, 3),
            "status": "success"
        }
    
    except TypeError as e:
        logger.error(f"❌ Error de parámetros en {category}.{tool_name}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Parámetros incorrectos para {tool_name}: {str(e)}"
        )
    
    except Exception as e:
        logger.error(f"❌ Error usando herramienta {category}.{tool_name}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error ejecutando herramienta: {str(e)}"
        )


@router.get("/tools/{category}/{tool_name}/info")
async def get_tool_info(category: str, tool_name: str):
    """Obtiene información de una herramienta específica"""
    if category not in tools_categories:
        raise HTTPException(
            status_code=404,
            detail=f"Categoría '{category}' no encontrada"
        )
    
    tools_instance = tools_categories[category]
    
    if not hasattr(tools_instance, tool_name):
        raise HTTPException(
            status_code=404,
            detail=f"Herramienta '{tool_name}' no encontrada"
        )
    
    tool_func = getattr(tools_instance, tool_name)
    
    if not callable(tool_func):
        raise HTTPException(
            status_code=400,
            detail=f"'{tool_name}' no es una función"
        )
    
    import inspect
    
    # Obtener firma de la función
    sig = inspect.signature(tool_func)
    params = {}
    
    for param_name, param in sig.parameters.items():
        params[param_name] = {
            "type": str(param.annotation) if param.annotation != inspect.Parameter.empty else "Any",
            "default": param.default if param.default != inspect.Parameter.empty else None,
            "required": param.default == inspect.Parameter.empty
        }
    
    return {
        "tool": f"{category}.{tool_name}",
        "doc": tool_func.__doc__ or "Sin documentación",
        "parameters": params,
        "category": category
    }

