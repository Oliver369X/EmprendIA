"""
Agent Context Manager - Gestiona contexto dinámico del agente
Permite que el agente edite valores automáticamente según la conversación
"""
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

from config import logger


class AgentContextManager:
    """Gestiona contexto dinámico que el agente puede modificar automáticamente"""
    
    def __init__(self):
        # Contexto dinámico por emprendedor
        self.dynamic_contexts = {}
    
    def get_context(
        self,
        entrepreneur_id: str,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Obtiene contexto completo del emprendedor
        
        Args:
            entrepreneur_id: ID del emprendedor
            conversation_id: ID de conversación (opcional)
        
        Returns:
            Contexto completo
        """
        if entrepreneur_id not in self.dynamic_contexts:
            self.dynamic_contexts[entrepreneur_id] = {
                "profile": {},
                "enterprises": [],
                "preferences": {},
                "learned_values": {},
                "conversation_history": [],
                "last_updated": datetime.now().isoformat()
            }
        
        return self.dynamic_contexts[entrepreneur_id]
    
    def update_from_conversation(
        self,
        entrepreneur_id: str,
        message: str,
        agent_response: Dict[str, Any],
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Actualiza contexto basado en la conversación
        El agente puede detectar y actualizar valores automáticamente
        
        Args:
            entrepreneur_id: ID del emprendedor
            message: Mensaje del usuario
            agent_response: Respuesta del agente
            conversation_id: ID de conversación
        
        Returns:
            Contexto actualizado
        """
        context = self.get_context(entrepreneur_id, conversation_id)
        
        # Detectar valores mencionados en el mensaje
        detected_values = self._detect_values_in_message(message)
        
        # Actualizar contexto con valores detectados
        if detected_values:
            context["learned_values"].update(detected_values)
            context["last_updated"] = datetime.now().isoformat()
            logger.info(f"📝 Contexto actualizado para {entrepreneur_id}: {detected_values}")
        
        # Extraer información de la respuesta del agente
        if agent_response.get("agent_insights"):
            for agent_name, insights in agent_response["agent_insights"].items():
                # Si el agente sugiere valores, guardarlos
                if "suggested_values" in insights:
                    context["learned_values"].update(insights["suggested_values"])
        
        # Guardar en historial
        context["conversation_history"].append({
            "timestamp": datetime.now().isoformat(),
            "message": message,
            "detected_values": detected_values,
            "conversation_id": conversation_id
        })
        
        # Mantener solo últimos 50 mensajes
        if len(context["conversation_history"]) > 50:
            context["conversation_history"] = context["conversation_history"][-50:]
        
        return context
    
    def _detect_values_in_message(self, message: str) -> Dict[str, Any]:
        """
        Detecta valores mencionados en el mensaje
        
        Args:
            message: Mensaje del usuario
        
        Returns:
            Dict con valores detectados
        """
        import re
        message_lower = message.lower()
        detected = {}
        
        # Detectar montos
        amounts = re.findall(r'(\d+(?:\.\d+)?)\s*(?:bs|bolivianos|bs\.)', message_lower)
        if amounts:
            detected["budget"] = float(amounts[-1])  # Último monto mencionado
            detected["budget_currency"] = "BS"
        
        # Detectar ciudades
        cities = ["la paz", "santa cruz", "cochabamba", "oruro", "potosí", "sucre", "tarija", "beni", "pando"]
        for city in cities:
            if city in message_lower:
                detected["city"] = city.title()
                break
        
        # Detectar tipo de negocio
        business_types = {
            "restaurante": "restaurant",
            "restaurant": "restaurant",
            "tienda": "retail",
            "retail": "retail",
            "servicio": "services",
            "servicios": "services",
            "manufactura": "manufacturing",
            "agricultura": "agriculture"
        }
        for keyword, bt in business_types.items():
            if keyword in message_lower:
                detected["business_type"] = bt
                break
        
        # Detectar fechas
        dates = re.findall(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', message)
        if dates:
            detected["mentioned_dates"] = dates
        
        # Detectar preferencias
        if "formalizar" in message_lower or "formalización" in message_lower:
            detected["wants_formalization"] = True
        
        if "préstamo" in message_lower or "prestamo" in message_lower:
            detected["interested_in_loan"] = True
        
        return detected
    
    def set_profile_value(
        self,
        entrepreneur_id: str,
        key: str,
        value: Any
    ):
        """Establece un valor en el perfil (puede ser llamado por el agente)"""
        context = self.get_context(entrepreneur_id)
        context["profile"][key] = value
        context["last_updated"] = datetime.now().isoformat()
        logger.info(f"📝 Perfil actualizado: {key} = {value}")
    
    def set_enterprise_value(
        self,
        entrepreneur_id: str,
        enterprise_id: Optional[str],
        key: str,
        value: Any
    ):
        """Establece un valor en un emprendimiento (puede ser llamado por el agente)"""
        context = self.get_context(entrepreneur_id)
        
        # Buscar o crear emprendimiento
        if enterprise_id:
            enterprise = next(
                (e for e in context["enterprises"] if e.get("id") == enterprise_id),
                None
            )
        else:
            # Si no hay ID, usar el primero o crear uno nuevo
            if context["enterprises"]:
                enterprise = context["enterprises"][0]
            else:
                enterprise = {"id": f"temp_{datetime.now().timestamp()}"}
                context["enterprises"].append(enterprise)
        
        enterprise[key] = value
        context["last_updated"] = datetime.now().isoformat()
        logger.info(f"📝 Emprendimiento actualizado: {key} = {value}")
    
    def get_context_for_agent(
        self,
        entrepreneur_id: str,
        conversation_id: Optional[str] = None
    ) -> str:
        """
        Genera texto de contexto para el agente
        
        Args:
            entrepreneur_id: ID del emprendedor
            conversation_id: ID de conversación
        
        Returns:
            Texto de contexto formateado
        """
        context = self.get_context(entrepreneur_id, conversation_id)
        
        context_parts = []
        
        # Perfil
        if context["profile"]:
            context_parts.append(f"Perfil: {json.dumps(context['profile'], ensure_ascii=False)}")
        
        # Valores aprendidos
        if context["learned_values"]:
            context_parts.append(f"Valores conocidos: {json.dumps(context['learned_values'], ensure_ascii=False)}")
        
        # Emprendimientos
        if context["enterprises"]:
            for ent in context["enterprises"]:
                context_parts.append(f"Emprendimiento: {json.dumps(ent, ensure_ascii=False)}")
        
        # Últimos mensajes relevantes
        if context["conversation_history"]:
            recent = context["conversation_history"][-3:]  # Últimos 3
            recent_summary = [
                f"- {msg['message'][:50]}..." 
                for msg in recent
            ]
            context_parts.append(f"Conversación reciente:\n" + "\n".join(recent_summary))
        
        return "\n\n".join(context_parts) if context_parts else "Sin contexto previo"
    
    def clear_context(self, entrepreneur_id: str):
        """Limpia contexto de un emprendedor"""
        if entrepreneur_id in self.dynamic_contexts:
            del self.dynamic_contexts[entrepreneur_id]
            logger.info(f"🗑️ Contexto limpiado para {entrepreneur_id}")


# Instancia global
agent_context_manager = AgentContextManager()



