"""
Audio Service - Integración con ElevenLabs para audio
Usa el SDK oficial de ElevenLabs
"""
from typing import Optional, BinaryIO
from io import BytesIO

from config import settings, logger

try:
    from elevenlabs.client import ElevenLabs
    from elevenlabs import VoiceSettings
    ELEVENLABS_AVAILABLE = True
except ImportError:
    ELEVENLABS_AVAILABLE = False
    logger.warning("⚠️ elevenlabs no instalado. Ejecuta: pip install elevenlabs")


class AudioService:
    """Servicio para convertir texto a voz usando ElevenLabs SDK oficial"""
    
    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.voice_id = settings.ELEVENLABS_VOICE_ID or "21m00Tcm4TlvDq8ikWAM"
        self.model_id = settings.ELEVENLABS_MODEL_ID or "eleven_multilingual_v2"
        
        # Inicializar cliente de ElevenLabs
        if self.api_key and ELEVENLABS_AVAILABLE:
            try:
                self.client = ElevenLabs(api_key=self.api_key)
                logger.info("✅ ElevenLabs cliente inicializado")
            except Exception as e:
                logger.error(f"❌ Error inicializando ElevenLabs: {str(e)}")
                self.client = None
        else:
            if not self.api_key:
                logger.warning("⚠️ ElevenLabs API key no configurada - audio deshabilitado")
            if not ELEVENLABS_AVAILABLE:
                logger.warning("⚠️ SDK de ElevenLabs no disponible - audio deshabilitado")
            self.client = None
    
    async def text_to_speech(
        self,
        text: str,
        voice_id: Optional[str] = None,
        model_id: Optional[str] = None,
        stability: float = 0.5,
        similarity_boost: float = 0.75,
        style: float = 0.0,
        use_speaker_boost: bool = True
    ) -> Optional[bytes]:
        """
        Convierte texto a voz usando ElevenLabs SDK oficial
        
        Args:
            text: Texto a convertir
            voice_id: ID de voz (opcional, usa default si no se proporciona)
            model_id: ID del modelo (opcional)
            stability: Estabilidad de la voz (0.0-1.0)
            similarity_boost: Similitud con la voz original (0.0-1.0)
            style: Estilo de la voz (0.0-1.0)
            use_speaker_boost: Usar boost de speaker
        
        Returns:
            Audio en formato MP3 (bytes) o None si hay error
        """
        if not self.client:
            logger.error("❌ ElevenLabs cliente no inicializado")
            return None
        
        if not text or len(text.strip()) == 0:
            logger.error("❌ Texto vacío")
            return None
        
        try:
            voice = voice_id or self.voice_id
            model = model_id or self.model_id
            
            logger.info(f"🎤 Convirtiendo texto a voz: {text[:50]}...")
            logger.debug(f"   Voice ID: {voice}, Model: {model}")
            
            # Usar SDK oficial de ElevenLabs
            audio_generator = self.client.text_to_speech.convert(
                voice_id=voice,
                text=text,
                model_id=model,
                voice_settings=VoiceSettings(
                    stability=stability,
                    similarity_boost=similarity_boost,
                    style=style,
                    use_speaker_boost=use_speaker_boost
                ),
                output_format="mp3_44100_128"  # MP3 44.1kHz 128kbps
            )
            
            # Convertir generator a bytes
            audio_bytes = BytesIO()
            for chunk in audio_generator:
                if chunk:
                    audio_bytes.write(chunk)
            
            audio_data = audio_bytes.getvalue()
            
            if audio_data:
                logger.info(f"✅ Audio generado exitosamente ({len(audio_data)} bytes)")
                return audio_data
            else:
                logger.error("❌ Audio generado está vacío")
                return None
        
        except Exception as e:
            logger.error(f"❌ Error en text_to_speech: {str(e)}")
            return None
    
    async def speech_to_text(
        self,
        audio_file: BinaryIO,
        language: str = "es"
    ) -> Optional[str]:
        """
        Convierte audio a texto usando OpenAI Whisper API
        
        Args:
            audio_file: Archivo de audio (MP3, WAV, etc.)
            language: Código de idioma (default: es - español)
        
        Returns:
            Texto transcrito o None si hay error
        """
        # Verificar si OpenAI API key está configurada
        openai_api_key = settings.OPENAI_API_KEY if hasattr(settings, 'OPENAI_API_KEY') else None
        
        if not openai_api_key:
            logger.warning("⚠️ OpenAI API key no configurada - STT no disponible")
            return None
        
        try:
            import httpx
            
            logger.info("🎤 Transcribiendo audio a texto con Whisper...")
            
            # Preparar archivo para Whisper API
            files = {
                'file': ('audio.mp3', audio_file, 'audio/mpeg'),
            }
            
            data = {
                'model': 'whisper-1',
                'language': language,
                'response_format': 'text'
            }
            
            headers = {
                'Authorization': f'Bearer {openai_api_key}'
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    'https://api.openai.com/v1/audio/transcriptions',
                    files=files,
                    data=data,
                    headers=headers
                )
                
                if response.status_code == 200:
                    transcription = response.text
                    logger.info(f"✅ Audio transcrito: {transcription[:100]}...")
                    return transcription
                else:
                    logger.error(f"❌ Error Whisper: {response.status_code} - {response.text}")
                    return None
        
        except Exception as e:
            logger.error(f"❌ Error en speech_to_text: {str(e)}")
            return None
    
    async def get_available_voices(self) -> list:
        """
        Obtiene lista de voces disponibles en ElevenLabs usando el SDK
        
        Returns:
            Lista de voces disponibles
        """
        if not self.client:
            # Si no hay cliente, retornar voces por defecto
            return self._get_default_voices()
        
        try:
            logger.info("🔍 Obteniendo voces disponibles de ElevenLabs...")
            
            # Usar SDK para obtener voces reales
            voices_response = self.client.voices.get_all()
            
            voices = []
            for voice in voices_response.voices:
                voices.append({
                    "voice_id": voice.voice_id,
                    "name": voice.name,
                    "description": voice.description or "Sin descripción",
                    "category": getattr(voice, 'category', 'unknown'),
                    "labels": getattr(voice, 'labels', {}),
                    "preview_url": getattr(voice, 'preview_url', None)
                })
            
            logger.info(f"✅ Obtenidas {len(voices)} voces de ElevenLabs")
            return voices
        
        except Exception as e:
            logger.warning(f"⚠️ Error obteniendo voces del API: {str(e)}")
            logger.info("   Usando voces por defecto")
            return self._get_default_voices()
    
    def _get_default_voices(self) -> list:
        """
        Retorna voces por defecto que soportan español
        """
        return [
            {
                "voice_id": "21m00Tcm4TlvDq8ikWAM",
                "name": "Rachel",
                "description": "Voz femenina clara, soporta español",
                "category": "premade",
                "language": "multilingual"
            },
            {
                "voice_id": "EXAVITQu4vr4xnSDxMaL",
                "name": "Bella",
                "description": "Voz femenina suave, soporta español",
                "category": "premade",
                "language": "multilingual"
            },
            {
                "voice_id": "ErXwobaYiN019PkySvjV",
                "name": "Antoni",
                "description": "Voz masculina profesional, soporta español",
                "category": "premade",
                "language": "multilingual"
            },
            {
                "voice_id": "ThT5KcBeYPX3keUQqHPh",
                "name": "Domi",
                "description": "Voz masculina dinámica, soporta español",
                "category": "premade",
                "language": "multilingual"
            }
        ]


# Instancia global
audio_service = AudioService()

