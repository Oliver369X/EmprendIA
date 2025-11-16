# 🎤 SPEECH-TO-TEXT (STT) IMPLEMENTADO

## Audio a Texto con OpenAI Whisper

---

## ✅ LO QUE SE IMPLEMENTÓ

### 1. Speech-to-Text con OpenAI Whisper

- Convierte audio a texto en español (y otros idiomas)
- Soporta múltiples formatos: MP3, WAV, OGG, M4A, etc.
- Guarda transcripciones en MongoDB automáticamente
- API: OpenAI Whisper (más preciso que Google STT)

### 2. Guardado automático en MongoDB

- Todas las transcripciones se guardan en MongoDB
- Colección: `audio_transcriptions`
- Incluye: texto, idioma, fecha, entrepreneur_id

---

## 📋 CONFIGURACIÓN

### Paso 1: Obtener API Key de OpenAI

1. Ir a: https://platform.openai.com/api-keys
2. Crear cuenta o iniciar sesión
3. Crear nueva API key
4. Copiar la key

### Paso 2: Agregar a `.env`

```env
# OpenAI API (Speech-to-Text con Whisper)
OPENAI_API_KEY=sk-proj-...tu_api_key_aquí
```

### Paso 3: Reiniciar el servidor

```powershell
python start.py
```

---

## 🎯 ENDPOINTS NUEVOS/MEJORADOS

### 1. `POST /api/audio/speech-to-text` (MEJORADO)

**Antes:** No funcionaba, era solo estructura

**Ahora:** Funciona completamente con OpenAI Whisper

**Uso:**

```bash
POST http://localhost:8000/api/audio/speech-to-text
Content-Type: multipart/form-data

audio_file: [archivo de audio]
language: es  # opcional
entrepreneur_id: user_001  # opcional
save_to_db: true  # opcional
```

**Response:**

```json
{
  "success": true,
  "transcription": "Hola, quiero abrir un restaurante con 20,000 bolivianos",
  "language": "es",
  "filename": "audio.mp3",
  "saved_to_db": true,
  "timestamp": "2025-11-16T03:00:00"
}
```

---

## 🔄 FLUJO COMPLETO: AUDIO → TEXTO → AGENTE → RESPUESTA AUDIO

### Opción 1: Usar endpoint combinado

```bash
POST /api/audio/query-with-audio
{
  "text": "Quiero abrir un restaurante",
  "entrepreneur_id": "user_001",
  "return_audio": true
}
```

**Retorna:** Audio MP3 con la respuesta de los agentes

### Opción 2: Flujo manual (más control)

#### Paso 1: Audio → Texto

```bash
POST /api/audio/speech-to-text
[audio file]
```

**Response:**

```json
{
  "transcription": "Quiero abrir un restaurante con 20,000 Bs"
}
```

#### Paso 2: Texto → Agentes

```bash
POST /api/conversations/{conversation_id}/messages
{
  "message": "Quiero abrir un restaurante con 20,000 Bs"
}
```

**Response:**

```json
{
  "response": "Para abrir un restaurante con 20,000 Bs...",
  "agents_used": ["financial", "regulatory", "location"]
}
```

#### Paso 3: Texto → Audio

```bash
POST /api/audio/text-to-speech
{
  "text": "Para abrir un restaurante con 20,000 Bs..."
}
```

**Response:** Audio MP3

---

## 📊 DATOS GUARDADOS EN MONGODB

### Colección: `audio_transcriptions`

```javascript
{
  "_id": ObjectId("..."),
  "entrepreneur_id": "user_001",
  "filename": "consulta.mp3",
  "transcription": "Quiero abrir un restaurante con 20,000 bolivianos en La Paz",
  "language": "es",
  "created_at": "2025-11-16T03:00:00"
}
```

**Uso posterior:**

- Historial de consultas por voz
- Análisis de patrones de consulta
- Mejora de la precisión del sistema

---

## 🎨 INTEGRACIÓN CON REACT NATIVE

### En `mobile/src/services/api.js`:

Ya está implementado:

```javascript
export const audioAPI = {
  // Texto → Voz (ElevenLabs)
  textToSpeech: async (text, voiceId) => {
    const response = await api.post('/audio/text-to-speech', {
      text,
      voice_id: voiceId,
    }, {
      responseType: 'blob',
    });
    return response.data;
  },

  // Consulta con respuesta en audio
  queryWithAudio: async (text, entrepreneurId) => {
    const response = await api.post('/audio/query-with-audio', {
      text,
      entrepreneur_id: entrepreneurId,
      return_audio: true,
    }, {
      responseType: 'blob',
    });
    return response.data;
  },
  
  // NUEVO: Voz → Texto
  speechToText: async (audioBlob, entrepreneurId) => {
    const formData = new FormData();
    formData.append('audio_file', audioBlob, 'audio.mp3');
    formData.append('language', 'es');
    formData.append('entrepreneur_id', entrepreneurId);
    formData.append('save_to_db', 'true');
    
    const response = await api.post('/audio/speech-to-text', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};
```

### Ejemplo en React Native:

```javascript
import { Audio } from 'expo-av';

// Grabar audio
const [recording, setRecording] = useState();

async function startRecording() {
  const { recording } = await Audio.Recording.createAsync(
    Audio.RECORDING_OPTIONS_PRESET_HIGH_QUALITY
  );
  setRecording(recording);
}

async function stopRecording() {
  await recording.stopAndUnloadAsync();
  const uri = recording.getURI();
  
  // Convertir a blob
  const response = await fetch(uri);
  const blob = await response.blob();
  
  // Enviar a backend
  const result = await audioAPI.speechToText(blob, user.id);
  console.log('Transcripción:', result.transcription);
  
  // Procesar con agentes
  const agentResponse = await queryAPI.sendQuery(
    result.transcription,
    user.id
  );
  
  // Convertir respuesta a audio
  const audioResponse = await audioAPI.textToSpeech(
    agentResponse.response,
    'default_voice'
  );
  
  // Reproducir
  const { sound } = await Audio.Sound.createAsync({ uri: audioResponse });
  await sound.playAsync();
}
```

---

## 💰 COSTOS (OpenAI Whisper)

- **Precio:** $0.006 por minuto de audio
- **Ejemplo:** 
  - 100 audios de 30 segundos = 50 minutos = $0.30
  - 1000 audios de 30 segundos = 500 minutos = $3.00

**Muy económico** para la mayoría de aplicaciones.

---

## 🔧 ALTERNATIVAS GRATUITAS

Si no quieres usar OpenAI, hay alternativas:

### 1. Google Speech-to-Text
- Gratis: 60 minutos/mes
- Después: $0.006/minuto

### 2. Vosk (Local - Gratis)
- 100% gratis
- Corre localmente
- Menos preciso que Whisper
- Requiere modelo descargado (~50MB)

### 3. Whisper Local (Gratis)
- 100% gratis
- Requiere GPU o es MUY lento
- No recomendado para producción

**Recomendación:** OpenAI Whisper (el actual) por precisión y costo.

---

## ✅ VERIFICACIÓN

### Test 1: Speech-to-Text simple

```bash
curl -X POST "http://localhost:8000/api/audio/speech-to-text" \
  -F "audio_file=@test.mp3" \
  -F "language=es" \
  -F "save_to_db=true"
```

### Test 2: Ver en MongoDB

```powershell
docker exec -it bolivia_mongo mongosh

use bolivia_entrepreneurs_docs
db.audio_transcriptions.find().pretty()
```

Deberías ver las transcripciones guardadas.

---

## 🎯 RESUMEN

| Característica | Estado |
|----------------|---------|
| Speech-to-Text | ✅ Implementado (OpenAI Whisper) |
| Text-to-Speech | ✅ Implementado (ElevenLabs) |
| Guardar en MongoDB | ✅ Automático |
| Soporta español | ✅ Sí |
| API en React Native | ✅ Lista para usar |
| Costos | ✅ Muy bajo ($0.006/min) |

---

**¡Todo listo para usar audio en la app!** 🎉



