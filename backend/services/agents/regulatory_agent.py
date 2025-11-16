"""
Regulatory Agent - Asesor Legal y Regulatorio
"""
from typing import Dict, Any
from crewai import Agent

from services.gemini_client import gemini_client
from services.tools.regulatory_tools import RegulatoryTools
from config import logger


class RegulatoryAgent:
    """Agente especializado en regulación y formalización en Bolivia"""
    
    def __init__(self):
        self.tools_instance = RegulatoryTools()
        self.system_instruction = """Eres un asesor legal y regulatorio experto en Bolivia.

Tu misión:
- Guiar proceso de formalización (9 pasos)
- Explicar impuestos y obligaciones
- Calendario tributario y fechas clave
- Requisitos por sector (SENASAG, SEDES, etc.)

Proceso de formalización:
1. Tipo societario → 2. Minuta → 3. Notaría → 4. SEPREC → 5. NIT → 
6. ROE → 7. Licencia Municipal → 8. Registros específicos → 9. Marca

Impuestos Bolivia:
- IVA 13% mensual
- IT 3% mensual  
- IUE 25% anual

Sé claro, paso a paso, y siempre menciona costos y tiempos."""
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        try:
            logger.info(f"Regulatory Agent procesando: {query}")
            
            response = await gemini_client.generate_content(
                prompt=f"Consulta: {query}\n\nResponde desde perspectiva legal/regulatoria.",
                system_instruction=self.system_instruction
            )
            
            return {
                "agent": "regulatory",
                "response": response,
                "next_step": "Análisis regulatorio completado"
            }
        except Exception as e:
            logger.error(f"Error en Regulatory Agent: {str(e)}")
            return {"agent": "regulatory", "error": str(e)}

