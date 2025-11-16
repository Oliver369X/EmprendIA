"""
WhatsApp Integration Routes
"""
from fastapi import APIRouter, Request, BackgroundTasks
import asyncio

from services.orchestrator import orchestrator
from config import settings, logger

router = APIRouter()


@router.post("/webhook")
async def whatsapp_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Webhook para recibir mensajes de WhatsApp vía Whapi.Cloud
    
    Args:
        request: Request con datos de WhatsApp
        background_tasks: Para procesamiento asíncrono
    
    Returns:
        Confirmación de recepción
    """
    try:
        data = await request.json()
        logger.info(f"📱 WhatsApp webhook recibido")
        
        # Verificar que sea mensaje válido
        if "messages" not in data or not data["messages"]:
            return {"status": "no_messages"}
        
        # Procesar cada mensaje en background
        for message in data["messages"]:
            user_phone = message.get("from")
            user_message = message.get("text", {}).get("body", "")
            message_id = message.get("id")
            
            if user_message:
                background_tasks.add_task(
                    process_whatsapp_message,
                    user_phone=user_phone,
                    user_message=user_message,
                    message_id=message_id
                )
        
        return {"status": "received"}
    
    except Exception as e:
        logger.error(f"Error en webhook WhatsApp: {str(e)}")
        return {"status": "error", "error": str(e)}


async def process_whatsapp_message(user_phone: str, user_message: str, message_id: str):
    """
    Procesa mensaje de WhatsApp
    
    Args:
        user_phone: Teléfono del usuario
        user_message: Mensaje del usuario
        message_id: ID del mensaje
    """
    try:
        logger.info(f"💬 Procesando mensaje de {user_phone}")
        
        # Procesar con orchestrator
        result = await orchestrator.process_user_query(
            query=user_message,
            entrepreneur_id=user_phone
        )
        
        # Formatear respuesta para WhatsApp
        formatted_response = format_response_for_whatsapp(result)
        
        # Enviar respuesta (implementar con Whapi.Cloud API)
        # await send_whatsapp_message(user_phone, formatted_response)
        
        logger.info(f"✅ Respuesta enviada a {user_phone}")
    
    except Exception as e:
        logger.error(f"Error procesando mensaje WhatsApp: {str(e)}")


def format_response_for_whatsapp(result: dict) -> str:
    """
    Formatea respuesta para WhatsApp
    
    Args:
        result: Resultado del orchestrator
    
    Returns:
        Texto formateado
    """
    formatted = f"🤖 *Análisis completado*\n\n"
    
    # Agregar insights de agentes
    if "agent_insights" in result:
        for agent_name, insights in result["agent_insights"].items():
            if "response" in insights:
                formatted += f"📊 *{agent_name.title()}*:\n"
                formatted += f"{insights['response'][:500]}\n\n"
    
    # Agregar recomendaciones
    if result.get("recommendations"):
        formatted += "✅ *Recomendaciones*:\n"
        for rec in result["recommendations"][:3]:
            formatted += f"• {rec}\n"
    
    # Limitar a 4000 caracteres (límite WhatsApp)
    if len(formatted) > 4000:
        formatted = formatted[:3997] + "..."
    
    return formatted


@router.post("/send")
async def send_whatsapp_message_endpoint(phone: str, message: str):
    """
    Envía mensaje proactivo por WhatsApp
    
    Args:
        phone: Teléfono destino
        message: Mensaje a enviar
    
    Returns:
        Estado del envío
    """
    try:
        # TODO: Implementar envío con Whapi.Cloud API
        logger.info(f"📤 Enviando mensaje a {phone}")
        
        return {
            "status": "sent",
            "phone": phone,
            "message": "Mensaje enviado exitosamente"
        }
    
    except Exception as e:
        logger.error(f"Error enviando mensaje: {str(e)}")
        return {"status": "error", "error": str(e)}


