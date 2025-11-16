"""
Entrepreneurs Routes - Endpoints para perfil de emprendedor
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from uuid import UUID
from pydantic import BaseModel

from database.postgres import get_db
from models.entrepreneur_profile import EntrepreneurProfile
from models.enterprise import Enterprise
from models.conversation import Conversation
from config import logger

router = APIRouter()


class ProfileUpdate(BaseModel):
    """Request para actualizar perfil"""
    bio: Optional[str] = None
    city: Optional[str] = None
    skills: Optional[list] = None
    years_experience: Optional[int] = None
    notification_preferences: Optional[dict] = None


@router.get("/entrepreneurs/{entrepreneur_id}/profile")
async def get_profile(
    entrepreneur_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Obtiene perfil completo del emprendedor"""
    if db is None:
        # Retornar perfil básico sin BD
        return {
            "user_id": entrepreneur_id,
            "total_queries": 0,
            "total_conversations": 0,
            "communities_joined": 0,
            "requires_db": True
        }
    
    try:
        # Obtener perfil
        result = await db.execute(
            select(EntrepreneurProfile).where(EntrepreneurProfile.user_id == UUID(entrepreneur_id))
        )
        profile = result.scalar_one_or_none()
        
        # Obtener emprendimientos
        enterprises_result = await db.execute(
            select(Enterprise).where(Enterprise.user_id == UUID(entrepreneur_id))
        )
        enterprises = enterprises_result.scalars().all()
        
        # Obtener estadísticas de conversaciones
        conversations_result = await db.execute(
            select(func.count(Conversation.id))
            .where(Conversation.entrepreneur_id == UUID(entrepreneur_id))
        )
        total_conversations = conversations_result.scalar() or 0
        
        if not profile:
            # Crear perfil básico si no existe
            profile = EntrepreneurProfile(
                user_id=UUID(entrepreneur_id),
                total_conversations=total_conversations
            )
            db.add(profile)
            await db.commit()
            await db.refresh(profile)
        
        return {
            "user_id": str(profile.user_id),
            "bio": profile.bio,
            "city": profile.city,
            "skills": profile.skills or [],
            "years_experience": profile.years_experience,
            "total_queries": profile.total_queries,
            "total_conversations": profile.total_conversations or total_conversations,
            "total_audio_queries": profile.total_audio_queries,
            "favorite_agents": profile.favorite_agents or [],
            "communities_joined": profile.communities_joined,
            "communities_created": profile.communities_created,
            "achievements": profile.achievements or {},
            "badges": profile.badges or [],
            "enterprises": [
                {
                    "id": str(ent.id),
                    "name": ent.name,
                    "business_type": ent.business_type,
                    "city": ent.city,
                    "is_formalized": ent.is_formalized
                }
                for ent in enterprises
            ],
            "created_at": profile.created_at.isoformat() if profile.created_at else None
        }
    
    except Exception as e:
        logger.error(f"❌ Error obteniendo perfil: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.put("/entrepreneurs/{entrepreneur_id}/profile")
async def update_profile(
    entrepreneur_id: str,
    data: ProfileUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Actualiza perfil del emprendedor"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        result = await db.execute(
            select(EntrepreneurProfile).where(EntrepreneurProfile.user_id == UUID(entrepreneur_id))
        )
        profile = result.scalar_one_or_none()
        
        if not profile:
            # Crear perfil si no existe
            profile = EntrepreneurProfile(user_id=UUID(entrepreneur_id))
            db.add(profile)
        
        # Actualizar campos
        if data.bio is not None:
            profile.bio = data.bio
        if data.city is not None:
            profile.city = data.city
        if data.skills is not None:
            profile.skills = data.skills
        if data.years_experience is not None:
            profile.years_experience = data.years_experience
        if data.notification_preferences is not None:
            profile.notification_preferences = data.notification_preferences
        
        profile.last_active_at = datetime.now()
        
        await db.commit()
        await db.refresh(profile)
        
        logger.info(f"✅ Perfil actualizado: {entrepreneur_id}")
        
        return {
            "success": True,
            "message": "Perfil actualizado exitosamente",
            "profile": {
                "user_id": str(profile.user_id),
                "bio": profile.bio,
                "city": profile.city,
                "skills": profile.skills
            }
        }
    
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error actualizando perfil: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/entrepreneurs/{entrepreneur_id}/enterprises")
async def get_enterprises(
    entrepreneur_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Obtiene emprendimientos de un emprendedor"""
    if db is None:
        return {"enterprises": [], "total": 0, "requires_db": True}
    
    try:
        result = await db.execute(
            select(Enterprise).where(Enterprise.user_id == UUID(entrepreneur_id))
        )
        enterprises = result.scalars().all()
        
        return {
            "total": len(enterprises),
            "enterprises": [
                {
                    "id": str(ent.id),
                    "name": ent.name,
                    "business_type": ent.business_type,
                    "city": ent.city,
                    "address": ent.address,
                    "initial_capital": ent.initial_capital,
                    "monthly_sales": ent.monthly_sales,
                    "is_formalized": ent.is_formalized,
                    "legal_structure": ent.legal_structure,
                    "created_at": ent.created_at.isoformat() if ent.created_at else None
                }
                for ent in enterprises
            ]
        }
    
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")



