"""
Conversations Routes - Endpoints para conversaciones persistentes
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import List, Optional
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel

from database.postgres import get_db
from models.conversation import Conversation, ConversationMessage
from models.entrepreneur_profile import EntrepreneurProfile
from services.conversation_context import context_manager
from services.orchestrator import orchestrator
from config import logger

router = APIRouter()


class ConversationCreate(BaseModel):
    """Request para crear conversación"""
    entrepreneur_id: str
    title: Optional[str] = None


class MessageCreate(BaseModel):
    """Request para enviar mensaje"""
    message: str


class ConversationResponse(BaseModel):
    """Response de conversación"""
    id: str
    title: Optional[str]
    total_messages: int
    last_message_at: Optional[datetime]
    created_at: datetime
    summary: Optional[str]


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(
    data: ConversationCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Crea una nueva conversación
    
    Args:
        data: Datos de la conversación
        db: Sesión de base de datos
    
    Returns:
        Conversación creada
    """
    if db is None:
        raise HTTPException(
            status_code=503,
            detail="Base de datos no disponible. Conversaciones requieren PostgreSQL."
        )
    
    try:
        # Validar que entrepreneur_id sea un UUID válido o generar uno
        try:
            entrepreneur_uuid = UUID(data.entrepreneur_id)
        except ValueError:
            # Si no es UUID válido, generar uno nuevo
            import uuid
            entrepreneur_uuid = uuid.uuid4()
            logger.warning(f"⚠️ entrepreneur_id no es UUID válido, generado nuevo: {entrepreneur_uuid}")
        
        conversation = Conversation(
            entrepreneur_id=entrepreneur_uuid,
            title=data.title or f"Conversación {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            context={},
            total_messages=0
        )
        
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
        
        logger.info(f"✅ Conversación creada: {conversation.id}")
        
        return ConversationResponse(
            id=str(conversation.id),
            title=conversation.title,
            total_messages=conversation.total_messages,
            last_message_at=conversation.last_message_at,
            created_at=conversation.created_at,
            summary=conversation.summary
        )
    
    except Exception as e:
        await db.rollback()
        error_msg = str(e)
        logger.error(f"❌ Error creando conversación: {error_msg}")
        
        # Si es error de autenticación, retornar conversación temporal
        if "password authentication" in error_msg.lower() or "connection" in error_msg.lower():
            logger.warning("⚠️ BD no disponible - usando modo temporal")
            import uuid
            temp_id = str(uuid.uuid4())
            return ConversationResponse(
                id=f"temp_{temp_id}",
                title=data.title or f"Conversación {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                total_messages=0,
                last_message_at=None,
                created_at=datetime.now(),
                summary=None
            )
        
        raise HTTPException(status_code=500, detail=f"Error: {error_msg}")


@router.get("/conversations")
async def get_conversations(
    entrepreneur_id: str = Query(..., description="ID del emprendedor"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Obtiene conversaciones de un emprendedor"""
    if db is None:
        # Retornar conversaciones en memoria si no hay BD
        history = orchestrator.get_conversation_history(entrepreneur_id)
        return {
            "total": len(history),
            "conversations": [
                {
                    "id": f"temp_{idx}",
                    "title": item.get("query", "")[:50],
                    "total_messages": 1,
                    "created_at": item.get("timestamp"),
                    "summary": None
                }
                for idx, item in enumerate(history[-limit:])
            ]
        }
    
    try:
        result = await db.execute(
            select(Conversation)
            .where(Conversation.entrepreneur_id == UUID(entrepreneur_id))
            .order_by(desc(Conversation.last_message_at))
            .limit(limit)
        )
        conversations = result.scalars().all()
        
        return {
            "total": len(conversations),
            "conversations": [
                {
                    "id": str(conv.id),
                    "title": conv.title,
                    "total_messages": conv.total_messages,
                    "last_message_at": conv.last_message_at,
                    "created_at": conv.created_at,
                    "summary": conv.summary
                }
                for conv in conversations
            ]
        }
    
    except Exception as e:
        logger.error(f"❌ Error obteniendo conversaciones: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Obtiene una conversación específica con su contexto"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        result = await db.execute(
            select(Conversation).where(Conversation.id == UUID(conversation_id))
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversación no encontrada")
        
        return {
            "id": str(conversation.id),
            "title": conversation.title,
            "total_messages": conversation.total_messages,
            "context": conversation.context,
            "summary": conversation.summary,
            "created_at": conversation.created_at,
            "last_message_at": conversation.last_message_at
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: str,
    data: MessageCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Envía mensaje en una conversación y procesa con agentes
    
    Args:
        conversation_id: ID de la conversación
        data: Mensaje a enviar
        db: Sesión de BD
    
    Returns:
        Respuesta del agente
    """
    # Si conversation_id es temporal o BD no disponible, usar orchestrator directamente
    if conversation_id.startswith("temp_") or db is None:
        try:
            # Extraer entrepreneur_id del conversation_id si es posible
            entrepreneur_id = "web_user"
            
            result = await orchestrator.process_user_query(
                query=data.message,
                entrepreneur_id=entrepreneur_id
            )
            
            # Extraer respuesta principal
            agent_responses = result.get("agent_insights", {})
            main_response = ""
            agents_used = []
            
            for agent_name, insights in agent_responses.items():
                agents_used.append(agent_name)
                if not main_response:
                    main_response = insights.get("response", "")
            
            if not main_response:
                main_response = result.get("unified_response", {}).get("summary", "Respuesta procesada")
            
            return {
                "id": f"msg_{datetime.now().timestamp()}",
                "message": data.message,
                "response": main_response,
                "timestamp": datetime.now().isoformat(),
                "agents_used": agents_used,
                "intent": result.get("query_intent"),
                "context": {}
            }
        except Exception as e:
            logger.error(f"❌ Error en orchestrator: {str(e)}")
            return {
                "id": f"msg_{datetime.now().timestamp()}",
                "message": data.message,
                "response": "Lo siento, hubo un error procesando tu consulta. Por favor intenta de nuevo.",
                "timestamp": datetime.now().isoformat(),
                "agents_used": [],
                "error": str(e)
            }
    
    try:
        # Obtener conversación
        result = await db.execute(
            select(Conversation).where(Conversation.id == UUID(conversation_id))
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversación no encontrada")
        
        # Obtener mensajes anteriores para contexto
        messages_result = await db.execute(
            select(ConversationMessage)
            .where(ConversationMessage.conversation_id == UUID(conversation_id))
            .order_by(ConversationMessage.created_at)
        )
        previous_messages = messages_result.scalars().all()
        
        # Construir contexto
        previous_messages_dict = [
            {
                "message": msg.message,
                "response": msg.response,
                "intent": msg.intent,
                "agents_used": msg.agents_used or []
            }
            for msg in previous_messages
        ]
        
        # Obtener perfil del emprendedor (opcional)
        profile_result = await db.execute(
            select(EntrepreneurProfile).where(EntrepreneurProfile.user_id == conversation.entrepreneur_id)
        )
        profile = profile_result.scalar_one_or_none()
        profile_dict = {
            "city": profile.city if profile else None,
            "skills": profile.skills if profile else []
        } if profile else {}
        
        # Construir contexto
        context = context_manager.build_context(
            conversation_id=conversation_id,
            previous_messages=previous_messages_dict,
            current_query=data.message,
            entrepreneur_profile=profile_dict
        )
        
        # Enriquecer query con contexto
        enhanced_query = context_manager.enhance_query_with_context(data.message, context)
        
        # Procesar con orchestrator
        orchestrator_response = await orchestrator.process_user_query(
            query=enhanced_query,
            entrepreneur_id=str(conversation.entrepreneur_id)
        )
        
        # Extraer respuesta principal
        agent_responses = orchestrator_response.get("agent_insights", {})
        main_response = ""
        agents_used = []
        
        for agent_name, insights in agent_responses.items():
            agents_used.append(agent_name)
            if not main_response:
                main_response = insights.get("response", "")
        
        # Crear mensaje en BD
        message = ConversationMessage(
            conversation_id=UUID(conversation_id),
            message=data.message,
            response=main_response,
            sender="user",
            intent=orchestrator_response.get("query_intent"),
            agents_used=agents_used,
            orchestrator_response=orchestrator_response,
            context_snapshot=context
        )
        
        db.add(message)
        
        # Actualizar conversación
        conversation.total_messages += 1
        conversation.last_message_at = datetime.now()
        conversation.context = context
        conversation.summary = context_manager._generate_summary(previous_messages_dict + [{
            "message": data.message,
            "intent": orchestrator_response.get("query_intent"),
            "agents_used": agents_used
        }])
        
        await db.commit()
        await db.refresh(message)
        
        logger.info(f"✅ Mensaje guardado en conversación {conversation_id}")
        
        return {
            "id": str(message.id),
            "message": data.message,
            "response": main_response,
            "timestamp": message.created_at.isoformat(),
            "agents_used": agents_used,
            "intent": message.intent,
            "context": context
        }
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error enviando mensaje: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/conversations/{conversation_id}/messages")
async def get_messages(
    conversation_id: str,
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Obtiene mensajes de una conversación"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        result = await db.execute(
            select(ConversationMessage)
            .where(ConversationMessage.conversation_id == UUID(conversation_id))
            .order_by(ConversationMessage.created_at)
            .limit(limit)
        )
        messages = result.scalars().all()
        
        return {
            "conversation_id": conversation_id,
            "total": len(messages),
            "messages": [
                {
                    "id": str(msg.id),
                    "message": msg.message,
                    "response": msg.response,
                    "sender": msg.sender,
                    "intent": msg.intent,
                    "agents_used": msg.agents_used or [],
                    "timestamp": msg.created_at.isoformat()
                }
                for msg in messages
            ]
        }
    
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

