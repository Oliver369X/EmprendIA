"""
Conversation Context Service - Manejo de contexto de conversaciones
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

from config import logger


class ConversationContextManager:
    """Gestiona el contexto de conversaciones para mantener coherencia"""
    
    def __init__(self):
        # Contexto en memoria (temporal, se guarda en BD)
        self.context_cache = {}
    
    def build_context(
        self,
        conversation_id: str,
        previous_messages: List[Dict],
        current_query: str,
        entrepreneur_profile: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Construye contexto para una consulta basado en historial
        
        Args:
            conversation_id: ID de la conversación
            previous_messages: Mensajes anteriores en la conversación
            current_query: Consulta actual
            entrepreneur_profile: Perfil del emprendedor
        
        Returns:
            Dict con contexto completo
        """
        context = {
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat(),
            "current_query": current_query,
            "message_count": len(previous_messages),
            "previous_topics": self._extract_topics(previous_messages),
            "mentioned_entities": self._extract_entities(previous_messages),
            "conversation_summary": self._generate_summary(previous_messages),
            "entrepreneur_context": entrepreneur_profile or {}
        }
        
        # Agregar información relevante de mensajes anteriores
        if previous_messages:
            last_5_messages = previous_messages[-5:]
            context["recent_messages"] = [
                {
                    "query": msg.get("message", ""),
                    "intent": msg.get("intent"),
                    "agents": msg.get("agents_used", [])
                }
                for msg in last_5_messages
            ]
        
        return context
    
    def _extract_topics(self, messages: List[Dict]) -> List[str]:
        """Extrae temas principales de la conversación"""
        topics = set()
        
        for msg in messages:
            intent = msg.get("intent")
            if intent:
                topics.add(intent)
            
            # Extraer palabras clave de queries
            query = msg.get("message", "").lower()
            if "presupuesto" in query or "dinero" in query:
                topics.add("finanzas")
            if "precio" in query or "mercado" in query:
                topics.add("mercado")
            if "formalizar" in query or "legal" in query:
                topics.add("legal")
            if "ubicación" in query or "zona" in query:
                topics.add("ubicación")
        
        return list(topics)
    
    def _extract_entities(self, messages: List[Dict]) -> Dict[str, Any]:
        """Extrae entidades mencionadas (montos, fechas, lugares, etc.)"""
        entities = {
            "amounts": [],
            "dates": [],
            "cities": [],
            "business_types": []
        }
        
        for msg in messages:
            query = msg.get("message", "")
            
            # Extraer montos (simplificado)
            import re
            amounts = re.findall(r'(\d+)\s*(?:bs|bolivianos|bs\.)', query.lower())
            entities["amounts"].extend(amounts)
            
            # Extraer ciudades
            cities = ["la paz", "santa cruz", "cochabamba", "oruro", "potosí", "sucre", "tarija", "beni", "pando"]
            for city in cities:
                if city in query.lower():
                    entities["cities"].append(city.title())
        
        # Eliminar duplicados
        entities["amounts"] = list(set(entities["amounts"]))
        entities["cities"] = list(set(entities["cities"]))
        
        return entities
    
    def _generate_summary(self, messages: List[Dict]) -> str:
        """Genera resumen de la conversación"""
        if not messages:
            return "Nueva conversación"
        
        topics = self._extract_topics(messages)
        entities = self._extract_entities(messages)
        
        summary_parts = []
        
        if topics:
            summary_parts.append(f"Temas: {', '.join(topics)}")
        
        if entities.get("cities"):
            summary_parts.append(f"Ciudades: {', '.join(entities['cities'])}")
        
        if entities.get("amounts"):
            summary_parts.append(f"Montos mencionados: {', '.join(entities['amounts'])} Bs")
        
        return ". ".join(summary_parts) if summary_parts else f"Conversación con {len(messages)} mensajes"
    
    def enhance_query_with_context(
        self,
        query: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Enriquece la consulta con contexto para mejor comprensión
        
        Args:
            query: Consulta original
            context: Contexto de la conversación
        
        Returns:
            Consulta enriquecida
        """
        # Si hay contexto previo, agregarlo al prompt
        context_parts = []
        
        if context.get("previous_topics"):
            context_parts.append(f"Temas anteriores: {', '.join(context['previous_topics'])}")
        
        if context.get("mentioned_entities", {}).get("amounts"):
            amounts = context["mentioned_entities"]["amounts"]
            context_parts.append(f"Montos mencionados antes: {', '.join(amounts)} Bs")
        
        if context.get("mentioned_entities", {}).get("cities"):
            cities = context["mentioned_entities"]["cities"]
            context_parts.append(f"Ciudades mencionadas: {', '.join(cities)}")
        
        if context_parts:
            enhanced_query = f"{query}\n\n[Contexto: {'; '.join(context_parts)}]"
            return enhanced_query
        
        return query
    
    def update_context_cache(self, conversation_id: str, context: Dict[str, Any]):
        """Actualiza caché de contexto en memoria"""
        self.context_cache[conversation_id] = {
            **context,
            "updated_at": datetime.now().isoformat()
        }
    
    def get_cached_context(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene contexto del caché"""
        return self.context_cache.get(conversation_id)


# Instancia global
context_manager = ConversationContextManager()



