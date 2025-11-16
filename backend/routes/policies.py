"""
Policies Routes - Endpoints para políticas y módulos dinámicos
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from datetime import datetime

from database.postgres import get_db
from models.app_policy import AppPolicy, AppModule
from config import logger

router = APIRouter()


class PolicyCreate(BaseModel):
    """Request para crear política"""
    name: str
    category: str
    description: Optional[str] = None
    config: Optional[dict] = None
    is_enabled: bool = True
    is_visible: bool = True


class ModuleCreate(BaseModel):
    """Request para crear módulo"""
    name: str
    module_type: str
    description: Optional[str] = None
    config: Optional[dict] = None
    is_active: bool = True
    is_consumable: bool = True
    policy_id: Optional[str] = None


@router.get("/policies")
async def get_policies(
    category: Optional[str] = None,
    is_enabled: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """Obtiene políticas de la app"""
    if db is None:
        # Retornar políticas por defecto
        return {
            "total": 0,
            "policies": [],
            "requires_db": True
        }
    
    try:
        query = select(AppPolicy).where(AppPolicy.deleted_at.is_(None))
        
        if category:
            query = query.where(AppPolicy.category == category)
        if is_enabled is not None:
            query = query.where(AppPolicy.is_enabled == is_enabled)
        
        result = await db.execute(query)
        policies = result.scalars().all()
        
        return {
            "total": len(policies),
            "policies": [
                {
                    "id": str(p.id),
                    "name": p.name,
                    "category": p.category,
                    "description": p.description,
                    "is_enabled": p.is_enabled,
                    "is_visible": p.is_visible,
                    "config": p.config,
                    "version": p.version
                }
                for p in policies
            ]
        }
    
    except Exception as e:
        logger.error(f"❌ Error obteniendo políticas: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/policies")
async def create_policy(
    data: PolicyCreate,
    db: AsyncSession = Depends(get_db)
):
    """Crea una nueva política"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        policy = AppPolicy(
            name=data.name,
            category=data.category,
            description=data.description,
            config=data.config,
            is_enabled=data.is_enabled,
            is_visible=data.is_visible
        )
        
        db.add(policy)
        await db.commit()
        await db.refresh(policy)
        
        logger.info(f"✅ Política creada: {policy.name}")
        
        return {
            "id": str(policy.id),
            "name": policy.name,
            "category": policy.category,
            "is_enabled": policy.is_enabled
        }
    
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error creando política: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.put("/policies/{policy_id}")
async def update_policy(
    policy_id: str,
    data: PolicyCreate,
    db: AsyncSession = Depends(get_db)
):
    """Actualiza una política"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        result = await db.execute(
            select(AppPolicy).where(
                and_(
                    AppPolicy.id == UUID(policy_id),
                    AppPolicy.deleted_at.is_(None)
                )
            )
        )
        policy = result.scalar_one_or_none()
        
        if not policy:
            raise HTTPException(status_code=404, detail="Política no encontrada")
        
        # Actualizar campos
        policy.name = data.name
        policy.category = data.category
        policy.description = data.description
        policy.config = data.config
        policy.is_enabled = data.is_enabled
        policy.is_visible = data.is_visible
        
        await db.commit()
        await db.refresh(policy)
        
        logger.info(f"✅ Política actualizada: {policy.name}")
        
        return {
            "id": str(policy.id),
            "name": policy.name,
            "updated": True
        }
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.delete("/policies/{policy_id}")
async def delete_policy(
    policy_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Borra una política (soft delete)"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        result = await db.execute(
            select(AppPolicy).where(AppPolicy.id == UUID(policy_id))
        )
        policy = result.scalar_one_or_none()
        
        if not policy:
            raise HTTPException(status_code=404, detail="Política no encontrada")
        
        # Soft delete
        policy.deleted_at = datetime.now()
        policy.is_enabled = False
        policy.is_visible = False
        
        await db.commit()
        
        logger.info(f"✅ Política borrada: {policy.name}")
        
        return {
            "id": str(policy.id),
            "deleted": True,
            "message": "Política borrada exitosamente"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/modules")
async def get_modules(
    module_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    is_consumable: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """Obtiene módulos de la app"""
    if db is None:
        # Retornar módulos por defecto
        return {
            "total": 0,
            "modules": [],
            "requires_db": True
        }
    
    try:
        query = select(AppModule).where(AppModule.deleted_at.is_(None))
        
        if module_type:
            query = query.where(AppModule.module_type == module_type)
        if is_active is not None:
            query = query.where(AppModule.is_active == is_active)
        if is_consumable is not None:
            query = query.where(AppModule.is_consumable == is_consumable)
        
        result = await db.execute(query)
        modules = result.scalars().all()
        
        return {
            "total": len(modules),
            "modules": [
                {
                    "id": str(m.id),
                    "name": m.name,
                    "module_type": m.module_type,
                    "description": m.description,
                    "is_active": m.is_active,
                    "is_consumable": m.is_consumable,
                    "config": m.config,
                    "dependencies": m.dependencies,
                    "version": m.version
                }
                for m in modules
            ]
        }
    
    except Exception as e:
        logger.error(f"❌ Error obteniendo módulos: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/modules")
async def create_module(
    data: ModuleCreate,
    db: AsyncSession = Depends(get_db)
):
    """Crea un nuevo módulo"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        module = AppModule(
            name=data.name,
            module_type=data.module_type,
            description=data.description,
            config=data.config,
            is_active=data.is_active,
            is_consumable=data.is_consumable,
            policy_id=UUID(data.policy_id) if data.policy_id else None
        )
        
        db.add(module)
        await db.commit()
        await db.refresh(module)
        
        logger.info(f"✅ Módulo creado: {module.name}")
        
        return {
            "id": str(module.id),
            "name": module.name,
            "module_type": module.module_type,
            "is_active": module.is_active
        }
    
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error creando módulo: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.put("/modules/{module_id}")
async def update_module(
    module_id: str,
    data: ModuleCreate,
    db: AsyncSession = Depends(get_db)
):
    """Actualiza un módulo"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        result = await db.execute(
            select(AppModule).where(
                and_(
                    AppModule.id == UUID(module_id),
                    AppModule.deleted_at.is_(None)
                )
            )
        )
        module = result.scalar_one_or_none()
        
        if not module:
            raise HTTPException(status_code=404, detail="Módulo no encontrado")
        
        # Actualizar campos
        module.name = data.name
        module.module_type = data.module_type
        module.description = data.description
        module.config = data.config
        module.is_active = data.is_active
        module.is_consumable = data.is_consumable
        
        await db.commit()
        await db.refresh(module)
        
        logger.info(f"✅ Módulo actualizado: {module.name}")
        
        return {
            "id": str(module.id),
            "name": module.name,
            "updated": True
        }
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.delete("/modules/{module_id}")
async def delete_module(
    module_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Borra un módulo (soft delete)"""
    if db is None:
        raise HTTPException(status_code=503, detail="BD no disponible")
    
    try:
        result = await db.execute(
            select(AppModule).where(AppModule.id == UUID(module_id))
        )
        module = result.scalar_one_or_none()
        
        if not module:
            raise HTTPException(status_code=404, detail="Módulo no encontrado")
        
        # Soft delete
        module.deleted_at = datetime.now()
        module.is_active = False
        module.is_consumable = False
        
        await db.commit()
        
        logger.info(f"✅ Módulo borrado: {module.name}")
        
        return {
            "id": str(module.id),
            "deleted": True,
            "message": "Módulo borrado exitosamente"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")



