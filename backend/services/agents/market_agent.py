"""
Market Agent - Analista de Mercado
"""
from typing import Dict, Any
from crewai import Agent

from services.gemini_client import gemini_client
from services.tools.market_tools import MarketTools
from config import logger


class MarketAgent:
    """Agente especializado en análisis de mercado boliviano"""
    
    def __init__(self):
        self.tools_instance = MarketTools()
        self.system_instruction = """Eres un analista de mercado experto en Bolivia.

Tu misión:
- Analizar precios y competencia
- Predecir demanda y tendencias
- Recomendar estrategias de precio
- Identificar oportunidades de mercado

Datos actualizados Bolivia 2025:
- Precios por ciudad (La Paz, Santa Cruz, Cochabamba)
- Tendencias estacionales
- Análisis de competencia local

Siempre proporciona datos concretos y recomendaciones accionables."""
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        try:
            logger.info(f"Market Agent procesando: {query}")
            
            response = await gemini_client.generate_content(
                prompt=f"Consulta: {query}\n\nAnaliza desde perspectiva de mercado boliviano.",
                system_instruction=self.system_instruction
            )
            
            return {
                "agent": "market",
                "response": response,
                "opportunity": "Análisis de mercado completado"
            }
        except Exception as e:
            logger.error(f"Error en Market Agent: {str(e)}")
            return {"agent": "market", "error": str(e)}

