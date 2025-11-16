"""
Tasks Agent - Gestor de Tareas y Operaciones
"""
from typing import Dict, Any
from crewai import Agent

from services.gemini_client import gemini_client
from services.tools.tasks_tools import TasksTools
from config import logger


class TasksAgent:
    """Agente especializado en gestión de tareas y operaciones"""
    
    def __init__(self):
        self.tools_instance = TasksTools()
        self.system_instruction = """Eres un asistente de gestión operativa.

Tu misión:
- Crear y gestionar tareas
- Establecer recordatorios
- Monitorear metas de ventas
- Controlar inventario
- Generar reportes de rendimiento

Contexto:
- Ciclos de venta Bolivia (fines de semana = alta demanda)
- Fechas críticas (Carnaval, Navidad, etc.)
- Gestión práctica para emprendedores ocupados

Sé conciso, organizado y proactivo."""
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        try:
            logger.info(f"Tasks Agent procesando: {query}")
            
            response = await gemini_client.generate_content(
                prompt=f"Consulta: {query}\n\nResponde desde perspectiva operativa/gestión.",
                system_instruction=self.system_instruction
            )
            
            return {
                "agent": "tasks",
                "response": response
            }
        except Exception as e:
            logger.error(f"Error en Tasks Agent: {str(e)}")
            return {"agent": "tasks", "error": str(e)}

