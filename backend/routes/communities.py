"""
Communities Routes - Endpoints para comunidades
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, or_
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel

from database.postgres import get_db
from models.community import Community, CommunityPost, CommunityComment
from models.community import community_members
from config import logger

router = APIRouter()


class CommunityCreate(BaseModel):
    """Request para crear comunidad"""
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    city: Optional[str] = None
    business_type: Optional[str] = None
    is_public: bool = True


class PostCreate(BaseModel):
    """Request para crear post"""
    title: str
    content: str
    post_type: str = "discussion"
    tags: Optional[List[str]] = None


@router.get("/communities")
async def get_communities(
    city: Optional[str] = None,
    business_type: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Obtiene comunidades disponibles"""
    if db is None:
        # Retornar comunidades por defecto
        return {
            "total": 3,
            "communities": [
                {
                    "id": "temp_1",
                    "name": "Emprendedores La Paz",
                    "description": "Comunidad de emprendedores en La Paz",
                    "member_count": 150,
                    "city": "La Paz",
                    "tags": ["restaurantes", "retail"]
                },
                {
                    "id": "temp_2",
                    "name": "Startups Santa Cruz",
                    "description": "Comunidad de startups en Santa Cruz",
                    "member_count": 200,
                    "city": "Santa Cruz",
                    "tags": ["tech", "servicios"]
                },
                {
                    "id": "temp_3",
                    "name": "Formalización Bolivia",
                    "description": "Ayuda con formalización de negocios",
                    "member_count": 300,
                    "city": None,
                    "tags": ["legal", "formalización"]
                }
            ]
        }
    
    try:
        query = select(Community).where(Community.is_public == True)
        
        if city:
            query = query.where(Community.city == city)
        if business_type:
            query = query.where(Community.business_type == business_type)
        
        query = query.order_by(desc(Community.member_count)).limit(limit)
        
        result = await db.execute(query)
        communities = result.scalars().all()
        
        return {
            "total": len(communities),
            "communities": [
                {
                    "id": str(comm.id),
                    "name": comm.name,
                    "description": comm.description,
                    "category": comm.category,
                    "tags": comm.tags or [],
                    "city": comm.city,
                    "business_type": comm.business_type,
                    "member_count": comm.member_count,
                    "post_count": comm.post_count,
                    "created_at": comm.created_at.isoformat() if comm.created_at else None
                }
                for comm in communities
            ]
        }
    
    except Exception as e:
        logger.error(f"❌ Error obteniendo comunidades: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/communities")
async def create_community(
    data: CommunityCreate,
    creator_id: str = Query(..., description="ID del creador"),
    db: AsyncSession = Depends(get_db)
):
    """Crea una nueva comunidad"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        community = Community(
            creator_id=UUID(creator_id),
            name=data.name,
            description=data.description,
            category=data.category,
            tags=data.tags,
            city=data.city,
            business_type=data.business_type,
            is_public=data.is_public
        )
        
        db.add(community)
        await db.commit()
        await db.refresh(community)
        
        logger.info(f"✅ Comunidad creada: {community.name}")
        
        return {
            "id": str(community.id),
            "name": community.name,
            "description": community.description,
            "member_count": community.member_count
        }
    
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error creando comunidad: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/communities/{community_id}/join")
async def join_community(
    community_id: str,
    entrepreneur_id: str = Query(..., description="ID del emprendedor"),
    db: AsyncSession = Depends(get_db)
):
    """Une un emprendedor a una comunidad"""
    if db is None:
        return {
            "success": True,
            "message": "Unido a comunidad (simulado - BD no disponible)"
        }
    
    try:
        # Verificar que la comunidad existe
        result = await db.execute(
            select(Community).where(Community.id == UUID(community_id))
        )
        community = result.scalar_one_or_none()
        
        if not community:
            raise HTTPException(status_code=404, detail="Comunidad no encontrada")
        
        # Verificar si ya es miembro
        # TODO: Implementar verificación de membresía
        
        # Agregar miembro (simplificado)
        community.member_count += 1
        await db.commit()
        
        logger.info(f"✅ Emprendedor {entrepreneur_id} unido a comunidad {community_id}")
        
        return {
            "success": True,
            "message": f"Unido a {community.name}",
            "community_id": community_id,
            "member_count": community.member_count
        }
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/communities/{community_id}/posts")
async def get_community_posts(
    community_id: str,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Obtiene posts de una comunidad"""
    if db is None:
        return {
            "total": 0,
            "posts": [],
            "requires_db": True
        }
    
    try:
        result = await db.execute(
            select(CommunityPost)
            .where(CommunityPost.community_id == UUID(community_id))
            .order_by(desc(CommunityPost.created_at))
            .limit(limit)
        )
        posts = result.scalars().all()
        
        return {
            "total": len(posts),
            "posts": [
                {
                    "id": str(post.id),
                    "title": post.title,
                    "content": post.content,
                    "post_type": post.post_type,
                    "likes_count": post.likes_count,
                    "comments_count": post.comments_count,
                    "tags": post.tags or [],
                    "created_at": post.created_at.isoformat() if post.created_at else None
                }
                for post in posts
            ]
        }
    
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")



