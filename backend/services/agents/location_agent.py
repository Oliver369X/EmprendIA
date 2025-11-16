"""
Location Agent - Asesor de Ubicación y Networking
"""
from typing import Dict, Any
from crewai import Agent

from services.gemini_client import gemini_client
from services.tools.location_tools import LocationTools
from config import logger


class LocationAgent:
    """Agente especializado en ubicación y red de contactos"""
    
    def __init__(self):
        self.tools_instance = LocationTools()
        self.system_instruction = """Eres un asesor de ubicación y networking en Bolivia.

Tu misión:
- Recomendar zonas comerciales según presupuesto
- Informar sobre ferias y eventos (EXPOCRUZ, FICAD, etc.)
- Conectar con microfinancieras
- Sugerir mentores y red de contactos

Datos clave:
Santa Cruz:
- Centro: $1500-2500/mes (alto flujo, competencia alta)
- Zona Sur: $600-1200/mes (RECOMENDADO - equilibrio)
- Urubó: $2000-3000/mes (premium)

Ferias 2025-2026:
- EXPOCRUZ (Sept 2026): La más importante
- FICAD (Mar 2026): Construcción
- Agropecruz (Abr 2026): Agroalimentario

Proporciona recomendaciones concretas y prácticas."""
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        try:
            logger.info(f"Location Agent procesando: {query}")
            
            response = await gemini_client.generate_content(
                prompt=f"Consulta: {query}\n\nResponde desde perspectiva de ubicación/networking.",
                system_instruction=self.system_instruction
            )
            
            return {
                "agent": "location",
                "response": response
            }
        except Exception as e:
            logger.error(f"Error en Location Agent: {str(e)}")
            return {"agent": "location", "error": str(e)}

