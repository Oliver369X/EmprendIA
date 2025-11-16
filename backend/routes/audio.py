"""
Audio Routes - Endpoints para audio input/output con ElevenLabs
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from typing import Optional
from pydantic import BaseModel
from io import BytesIO

from services.audio_service import audio_service
from services.orchestrator import orchestrator
from config import logger
from datetime import datetime

router = APIRouter()


class TextToSpeechRequest(BaseModel):
    """Request para texto a voz"""
    text: str
    voice_id: Optional[str] = None
    entrepreneur_id: Optional[str] = None


class AgentAudioQueryRequest(BaseModel):
    """Request para consulta con audio"""
    audio_base64: Optional[str] = None  # Audio en base64
    entrepreneur_id: Optional[str] = None


@router.post("/text-to-speech")
async def text_to_speech(request: TextToSpeechRequest):
    """
    Convierte texto a voz usando ElevenLabs
    
    Args:
        request: Texto a convertir y opciones
    
    Returns:
        Audio MP3
    """
    try:
        if not audio_service.api_key:
            raise HTTPException(
                status_code=503,
                detail="ElevenLabs API key no configurada. Agrega ELEVENLABS_API_KEY en .env"
            )
        
        logger.info(f"🎤 TTS: {request.text[:50]}...")
        
        audio_data = await audio_service.text_to_speech(
            text=request.text,
            voice_id=request.voice_id
        )
        
        if not audio_data:
            raise HTTPException(
                status_code=500,
                detail="Error generando audio"
            )
        
        return StreamingResponse(
            BytesIO(audio_data),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=response.mp3"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error en TTS: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error generando audio: {str(e)}"
        )


@router.post("/query-with-audio")
async def query_with_audio(
    text: str,
    entrepreneur_id: Optional[str] = None,
    return_audio: bool = True
):
    """
    Procesa consulta y retorna respuesta en audio
    
    Args:
        text: Texto de la consulta
        entrepreneur_id: ID del emprendedor
        return_audio: Si True, retorna audio; si False, retorna JSON con audio_url
    
    Returns:
        Audio MP3 o JSON con audio y texto
    """
    try:
        # Procesar consulta con orchestrator
        logger.info(f"🤖 Consulta con audio: {text[:50]}...")
        
        result = await orchestrator.process_user_query(
            query=text,
            entrepreneur_id=entrepreneur_id or "audio_user"
        )
        
        # Extraer texto de respuesta
        response_text = ""
        if "agent_insights" in result:
            for agent, insights in result["agent_insights"].items():
                response_text += f"\n\n{insights.get('response', '')}"
        
        # Generar audio
        if return_audio:
            audio_data = await audio_service.text_to_speech(text=response_text)
            
            if audio_data:
                return StreamingResponse(
                    BytesIO(audio_data),
                    media_type="audio/mpeg",
                    headers={
                        "Content-Disposition": "attachment; filename=response.mp3"
                    }
                )
        
        # Si no se puede generar audio o return_audio=False, retornar JSON
        return {
            "query": text,
            "response_text": response_text,
            "response_data": result,
            "audio_available": audio_service.api_key is not None,
            "message": "Use /api/audio/text-to-speech para generar audio"
        }
    
    except Exception as e:
        logger.error(f"❌ Error en query-with-audio: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando consulta: {str(e)}"
        )


@router.post("/speech-to-text")
async def speech_to_text(
    audio_file: UploadFile = File(...),
    language: str = "es",
    entrepreneur_id: Optional[str] = None,
    save_to_db: bool = True
):
    """
    Convierte audio a texto usando OpenAI Whisper
    
    Args:
        audio_file: Archivo de audio (MP3, WAV, OGG, etc.)
        language: Código de idioma (default: es)
        entrepreneur_id: ID del emprendedor (opcional)
        save_to_db: Si guardar en MongoDB (default: True)
    
    Returns:
        Texto transcrito
    """
    if not audio_service.client:
        raise HTTPException(
            status_code=503,
            detail="Audio service no configurado. Agrega OPENAI_API_KEY en .env"
        )
    
    try:
        logger.info(f"🎤 STT: Procesando audio {audio_file.filename}")
        
        # Leer archivo
        contents = await audio_file.read()
        
        # Convertir a texto
        from io import BytesIO
        audio_bytes = BytesIO(contents)
        transcription = await audio_service.speech_to_text(audio_bytes, language)
        
        if not transcription:
            raise HTTPException(
                status_code=500,
                detail="No se pudo transcribir el audio"
            )
        
        # Guardar en MongoDB si está disponible y save_to_db=True
        if save_to_db:
            try:
                from database.mongodb import get_mongodb
                mongo_db = get_mongodb()
                
                if mongo_db is not None:
                    collection = mongo_db["audio_transcriptions"]
                    await collection.insert_one({
                        "entrepreneur_id": entrepreneur_id,
                        "filename": audio_file.filename,
                        "transcription": transcription,
                        "language": language,
                        "created_at": datetime.now().isoformat()
                    })
                    logger.info("✅ Transcripción guardada en MongoDB")
            except Exception as e:
                logger.warning(f"⚠️ No se pudo guardar en MongoDB: {str(e)}")
        
        return {
            "success": True,
            "transcription": transcription,
            "language": language,
            "filename": audio_file.filename,
            "saved_to_db": save_to_db,
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error en STT: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando audio: {str(e)}"
        )


@router.get("/voices")
async def get_voices():
    """Obtiene voces disponibles en ElevenLabs"""
    voices = await audio_service.get_available_voices()
    
    return {
        "service": "ElevenLabs",
        "configured": audio_service.api_key is not None,
        "sdk_available": audio_service.client is not None,
        "voices": voices,
        "total": len(voices),
        "current_voice": audio_service.voice_id,
        "default_model": audio_service.model_id
    }

