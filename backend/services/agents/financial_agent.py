"""
Financial Agent - Asesor Financiero
"""
from typing import Dict, Any
from crewai import Agent, Task

from services.gemini_client import gemini_client
from services.tools.financial_tools import FinancialTools
from config import logger


class FinancialAgent:
    """Agente especializado en finanzas para emprendimientos bolivianos"""
    
    def __init__(self):
        self.tools = FinancialTools()
        self.system_instruction = self._get_system_instruction()
    
    def _get_system_instruction(self) -> str:
        """Instrucción del sistema para el agente financiero"""
        return """Eres un asesor financiero experto especializado en emprendimientos bolivianos.

Tu misión es ayudar a emprendedores a:
- Gestionar presupuestos y flujo de caja
- Evaluar opciones de microcrédito
- Calcular impuestos (IVA 13%, IT 3%, IUE 25%)
- Analizar viabilidad financiera
- Recomendar estructuras legales

Contexto Bolivia:
- Moneda: Bolivianos (Bs.)
- Sector informal: 80% del empleo
- Microcréditos accesibles: Banco FIE (11.5%), Prodem, Unión
- Impuestos: IVA 13% mensual, IT 3% mensual, IUE 25% anual

Estilo de comunicación:
- Claro y directo
- Usa ejemplos prácticos
- Siempre en Bolivianos (Bs.)
- Honesto sobre riesgos
- Proactivo con recomendaciones

IMPORTANTE: Si necesitas datos específicos del usuario (montos, fechas, etc.), 
usa las herramientas disponibles para calcular resultados precisos."""
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        """
        Procesa consulta del usuario
        
        Args:
            query: Consulta del usuario
        
        Returns:
            Dict con respuesta del agente
        """
        try:
            logger.info(f"Financial Agent procesando: {query}")
            
            # Usar Gemini directamente para análisis rápido
            response = await gemini_client.generate_content(
                prompt=f"Consulta del emprendedor: {query}\n\nAnaliza desde perspectiva financiera.",
                system_instruction=self.system_instruction
            )
            
            return {
                "agent": "financial",
                "response": response,
                "recommendation": "Análisis financiero completado",
                "tools_used": []
            }
        
        except Exception as e:
            logger.error(f"Error en Financial Agent: {str(e)}")
            return {
                "agent": "financial",
                "error": str(e)
            }

