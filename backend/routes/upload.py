"""
Upload Routes - Subir documentos (PDF, Excel, imágenes) como fuente de información
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path
import uuid

from config import settings, logger
from services.document_processor import document_processor
from database.postgres import get_db
from database.mongodb import get_mongodb
from datetime import datetime

router = APIRouter()


@router.post("/documents")
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = "anonymous",
    background_tasks: BackgroundTasks = None
):
    """
    Sube documento para análisis
    
    Args:
        file: Archivo (PDF, Excel, CSV, imagen)
        user_id: ID del usuario
        background_tasks: Para procesamiento async
    
    Returns:
        Información del archivo subido
    """
    try:
        # Validar tipo de archivo
        allowed_types = {
            "application/pdf": ".pdf",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
            "text/csv": ".csv",
            "image/jpeg": ".jpg",
            "image/png": ".png"
        }
        
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Tipo de archivo no permitido. Tipos aceptados: PDF, Excel, CSV, JPG, PNG"
            )
        
        # Validar tamaño (máx 25MB)
        contents = await file.read()
        file_size_mb = len(contents) / (1024 * 1024)
        
        if file_size_mb > settings.MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=400,
                detail=f"Archivo muy grande. Máximo: {settings.MAX_FILE_SIZE_MB}MB"
            )
        
        # Generar ID único
        upload_id = str(uuid.uuid4())
        file_ext = allowed_types[file.content_type]
        
        # Crear directorio del usuario
        user_dir = Path(settings.UPLOAD_DIR) / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        
        # Guardar archivo
        file_path = user_dir / f"{upload_id}{file_ext}"
        with open(file_path, "wb") as f:
            f.write(contents)
        
        logger.info(f"📎 Archivo guardado: {file_path}")
        
        # Procesar documento inmediatamente
        doc_result = await document_processor.process_document(
            file_path=str(file_path),
            file_content=contents
        )
        
        # Guardar resultado en MongoDB si está disponible
        try:
            from database.mongodb import get_mongodb
            mongo_db = get_mongodb()  # Es síncrono, no async
        except:
            mongo_db = None
        
        if mongo_db is not None:
            try:
                collection = mongo_db["document_uploads"]
                await collection.insert_one({
                    "upload_id": upload_id,
                    "user_id": user_id,
                    "filename": file.filename,
                    "file_type": file_ext,
                    "file_size_mb": round(file_size_mb, 2),
                    "processed_data": doc_result,
                    "status": "processed",
                    "created_at": datetime.now().isoformat()
                })
            except Exception as e:
                logger.warning(f"⚠️ No se pudo guardar en MongoDB: {str(e)}")
        
        return {
            "upload_id": upload_id,
            "filename": file.filename,
            "file_type": file_ext,
            "file_size_mb": round(file_size_mb, 2),
            "status": "processed",
            "message": "Documento procesado exitosamente",
            "path": str(file_path),
            "summary": doc_result.get("summary") if doc_result.get("success") else None,
            "document_type": doc_result.get("type") if doc_result.get("success") else None
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error subiendo archivo: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error subiendo archivo: {str(e)}"
        )


@router.get("/documents/{upload_id}")
async def get_document_status(upload_id: str):
    """
    Obtiene estado del procesamiento de un documento
    
    Args:
        upload_id: ID del upload
    
    Returns:
        Estado del procesamiento
    """
    try:
        # TODO: Consultar estado en BD
        
        return {
            "upload_id": upload_id,
            "status": "processing",
            "message": "Documento en procesamiento"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=404,
            detail=f"Documento no encontrado: {str(e)}"
        )


async def process_document(file_path: str, upload_id: str, user_id: str):
    """
    Procesa documento subido (ETL pipeline)
    
    Args:
        file_path: Ruta del archivo
        upload_id: ID del upload
        user_id: ID del usuario
    """
    try:
        logger.info(f"🔄 Procesando documento: {upload_id}")
        
        # TODO: Implementar pipeline ETL
        # 1. Extraer datos (PDF/Excel/OCR)
        # 2. Normalizar datos
        # 3. Enriquecer con agentes
        # 4. Guardar en MongoDB
        # 5. Notificar usuario
        
        logger.info(f"✅ Documento procesado: {upload_id}")
    
    except Exception as e:
        logger.error(f"Error procesando documento: {str(e)}")


