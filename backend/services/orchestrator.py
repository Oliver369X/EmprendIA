"""
Multi-Agent Orchestrator
Coordina los 5 agentes especializados
"""
from typing import Dict, List, Any
from datetime import datetime
import re
import asyncio

from services.agents.financial_agent import FinancialAgent
from services.agents.market_agent import MarketAgent
from services.agents.regulatory_agent import RegulatoryAgent
from services.agents.tasks_agent import TasksAgent
from services.agents.location_agent import LocationAgent
from services.gemini_client import gemini_client
from services.agent_context_manager import agent_context_manager
from config import logger


class MultiAgentOrchestrator:
    """Orchestrador que coordina múltiples agentes para resolver consultas complejas"""
    
    def __init__(self):
        # Inicializar agentes
        self.financial_agent = FinancialAgent()
        self.market_agent = MarketAgent()
        self.regulatory_agent = RegulatoryAgent()
        self.tasks_agent = TasksAgent()
        self.location_agent = LocationAgent()
        
        # Historial de conversaciones
        self.conversation_history = []
        
        logger.info("✅ Orchestrator inicializado con 5 agentes")
    
    async def process_user_query(self, query: str, entrepreneur_id: str = None) -> Dict[str, Any]:
        """
        Procesa consulta del usuario
        
        Args:
            query: Consulta del usuario
            entrepreneur_id: ID del emprendedor
        
        Returns:
            Dict con respuesta unificada
        """
        try:
            start_time = datetime.now()
            
            logger.info(f"\n{'='*60}")
            logger.info(f"📝 CONSULTA: {query}")
            logger.info(f"👤 Usuario: {entrepreneur_id or 'Anónimo'}")
            logger.info(f"{'='*60}\n")
            
            # PASO 0: Obtener contexto dinámico del emprendedor
            dynamic_context = agent_context_manager.get_context_for_agent(
                entrepreneur_id=entrepreneur_id or "anonymous"
            )
            
            # Enriquecer query con contexto dinámico
            if dynamic_context and dynamic_context != "Sin contexto previo":
                enhanced_query = f"{query}\n\n[Contexto del usuario: {dynamic_context}]"
                logger.debug(f"📝 Query enriquecido con contexto dinámico")
            else:
                enhanced_query = query
            
            # PASO 1: Detectar intención y agentes necesarios
            intent = self._detect_intent(enhanced_query)
            logger.info(f"🎯 Intención detectada: {intent['main_intent']}")
            logger.info(f"🤖 Agentes requeridos: {', '.join(intent['agents'])}\n")
            
            # PASO 2: Ejecutar agentes en paralelo (usar query original, no enhanced)
            agent_responses = await self._execute_agents_parallel(intent, query)
            
            # PASO 3: Coordinar y validar respuestas
            unified_response = self._coordinate_responses(agent_responses, intent)
            
            # PASO 4: Calcular tiempo de procesamiento
            processing_time = (datetime.now() - start_time).total_seconds()
            unified_response["processing_time"] = round(processing_time, 2)
            unified_response["timestamp"] = datetime.now().isoformat()
            
            # Actualizar contexto dinámico con la conversación
            if entrepreneur_id:
                agent_context_manager.update_from_conversation(
                    entrepreneur_id=entrepreneur_id,
                    message=query,
                    agent_response=unified_response
                )
            
            # Guardar en historial
            self.conversation_history.append({
                "timestamp": datetime.now().isoformat(),
                "entrepreneur_id": entrepreneur_id,
                "query": query,
                "intent": intent,
                "responses": agent_responses,
                "unified_response": unified_response
            })
            
            logger.info(f"✅ Procesamiento completado en {processing_time:.2f}s\n")
            
            return unified_response
        
        except Exception as e:
            logger.error(f"❌ Error en orchestrator: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "query_intent": "ERROR",
                "timestamp": datetime.now().isoformat()
            }
    
    def _detect_intent(self, query: str) -> Dict[str, Any]:
        """
        Detecta intención del usuario y mapea a agentes
        
        Args:
            query: Consulta del usuario
        
        Returns:
            Dict con intención y agentes requeridos
        """
        query_lower = query.lower()
        
        # Mapeo de palabras clave a intenciones
        intent_mapping = {
            "presupuesto|costo|gasto|inversión|dinero|capital|financiar|microcrédito|préstamo|impuesto": {
                "intent": "FINANCIAL_ANALYSIS",
                "agents": ["financial"]
            },
            "precio|competencia|mercado|demanda|venta|cliente|competidor": {
                "intent": "MARKET_ANALYSIS",
                "agents": ["market"]
            },
            "impuesto|permiso|formalizar|legal|regulación|nit|licencia|seprec": {
                "intent": "REGULATORY_COMPLIANCE",
                "agents": ["regulatory"]
            },
            "tarea|recordar|programar|meta|objetivo|inventario": {
                "intent": "TASK_MANAGEMENT",
                "agents": ["tasks"]
            },
            "ubicación|zona|local|feria|conectar|red|lugar|dónde": {
                "intent": "LOCATION_NETWORK",
                "agents": ["location"]
            }
        }
        
        detected_intents = []
        required_agents = set()
        
        # Buscar palabras clave
        for keywords, mapping in intent_mapping.items():
            if re.search(keywords, query_lower):
                detected_intents.append(mapping["intent"])
                required_agents.update(mapping["agents"])
        
        # Consultas complejas (abrir negocio, empezar, etc.)
        complex_keywords = ["abrir", "empezar", "iniciar", "nuevo negocio", "quiero", "comenzar"]
        is_complex = any(kw in query_lower for kw in complex_keywords)
        
        if is_complex and len(detected_intents) == 0:
            # Consulta completa: requiere múltiples agentes
            detected_intents = ["COMPREHENSIVE_ANALYSIS"]
            required_agents = {"financial", "regulatory", "location"}
        
        # Default: si no hay intención clara
        if not detected_intents:
            detected_intents = ["GENERAL_INQUIRY"]
            required_agents = {"financial"}  # Financial por defecto
        
        return {
            "main_intent": detected_intents[0],
            "secondary_intents": detected_intents[1:],
            "agents": list(required_agents),
            "confidence": 0.85,
            "is_complex": is_complex
        }
    
    async def _execute_agents_parallel(self, intent: Dict, query: str) -> Dict[str, Any]:
        """
        Ejecuta agentes requeridos en paralelo
        
        Args:
            intent: Intención detectada
            query: Consulta original
        
        Returns:
            Dict con respuestas de cada agente
        """
        responses = {}
        
        # Crear tareas asíncronas para cada agente
        tasks = []
        agent_names = []
        
        for agent_name in intent["agents"]:
            logger.info(f"  ⚙️ Activando {agent_name.upper()} Agent...")
            
            if agent_name == "financial":
                tasks.append(self.financial_agent.process_query(query))
                agent_names.append("financial")
            
            elif agent_name == "market":
                tasks.append(self.market_agent.process_query(query))
                agent_names.append("market")
            
            elif agent_name == "regulatory":
                tasks.append(self.regulatory_agent.process_query(query))
                agent_names.append("regulatory")
            
            elif agent_name == "tasks":
                tasks.append(self.tasks_agent.process_query(query))
                agent_names.append("tasks")
            
            elif agent_name == "location":
                tasks.append(self.location_agent.process_query(query))
                agent_names.append("location")
        
        # Ejecutar en paralelo
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for agent_name, result in zip(agent_names, results):
                if isinstance(result, Exception):
                    logger.error(f"    ❌ {agent_name} falló: {str(result)}")
                    responses[agent_name] = {"error": str(result)}
                else:
                    logger.info(f"    ✅ {agent_name.upper()} completó")
                    responses[agent_name] = result
        
        return responses
    
    def _coordinate_responses(self, responses: Dict, intent: Dict) -> Dict[str, Any]:
        """
        Coordina respuestas de múltiples agentes
        
        Args:
            responses: Respuestas de cada agente
            intent: Intención original
        
        Returns:
            Dict con respuesta unificada
        """
        logger.info("\n  🔄 Coordinando respuestas...")
        
        coordinated = {
            "status": "success",
            "query_intent": intent["main_intent"],
            "agent_insights": responses,
            "recommendations": [],
            "warnings": [],
            "next_steps": []
        }
        
        # Extraer recomendaciones de cada agente
        for agent_name, response in responses.items():
            if "error" not in response:
                # Agregar recomendación principal del agente
                if "recommendation" in response:
                    coordinated["recommendations"].append(f"💰 {response['recommendation']}")
                elif "opportunity" in response:
                    coordinated["recommendations"].append(f"📊 {response['opportunity']}")
                elif "next_step" in response:
                    coordinated["recommendations"].append(f"⚖️ {response['next_step']}")
        
        # Definir próximos pasos
        coordinated["next_steps"] = self._define_next_steps(intent, responses)
        
        # Detectar conflictos o advertencias
        coordinated["warnings"] = self._detect_conflicts(responses)
        
        logger.info("  ✅ Coordinación completada")
        
        return coordinated
    
    def _define_next_steps(self, intent: Dict, responses: Dict) -> List[Dict]:
        """Define próximos pasos basado en análisis"""
        steps = []
        
        if "FINANCIAL" in intent.get("main_intent", ""):
            steps.append({
                "action": "Revisar presupuesto detallado",
                "timeline": "Esta semana",
                "priority": "high"
            })
        
        if "REGULATORY" in intent.get("main_intent", ""):
            steps.append({
                "action": "Iniciar trámites de formalización",
                "timeline": "Próximas 2 semanas",
                "priority": "high"
            })
        
        if "LOCATION" in intent.get("main_intent", ""):
            steps.append({
                "action": "Visitar zonas comerciales recomendadas",
                "timeline": "Esta semana",
                "priority": "medium"
            })
        
        if "COMPREHENSIVE" in intent.get("main_intent", ""):
            steps.extend([
                {
                    "action": "1. Definir presupuesto inicial",
                    "timeline": "Día 1-2",
                    "priority": "high"
                },
                {
                    "action": "2. Iniciar formalización",
                    "timeline": "Día 3-7",
                    "priority": "high"
                },
                {
                    "action": "3. Evaluar ubicaciones",
                    "timeline": "Semana 2",
                    "priority": "medium"
                }
            ])
        
        return steps
    
    def _detect_conflicts(self, responses: Dict) -> List[str]:
        """Detecta conflictos entre recomendaciones de agentes"""
        warnings = []
        
        # Ejemplo: si Financial recomienda bajo presupuesto pero Location sugiere zona cara
        if "financial" in responses and "location" in responses:
            # Lógica de validación cruzada
            pass
        
        return warnings
    
    def get_conversation_history(self, entrepreneur_id: str = None) -> List[Dict]:
        """
        Obtiene historial de conversaciones
        
        Args:
            entrepreneur_id: Filtrar por emprendedor
        
        Returns:
            Lista de conversaciones
        """
        if entrepreneur_id:
            return [
                conv for conv in self.conversation_history
                if conv.get("entrepreneur_id") == entrepreneur_id
            ]
        return self.conversation_history


# Instancia global del orchestrator
orchestrator = MultiAgentOrchestrator()

