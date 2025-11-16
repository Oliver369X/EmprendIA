# 💾 GUARDAR TODO EN LA BASE DE DATOS

## Sistema Mejorado para Guardar Todas las Interacciones

---

## ✅ QUÉ SE GUARDA AHORA

### 1. Conversaciones y Mensajes ✅

**Modelo:** `Conversation` + `ConversationMessage`

**Se guarda:**
- Cada conversación nueva
- Todos los mensajes (usuario y agente)
- Contexto completo de la conversación
- Intención detectada
- Agentes usados
- Respuesta completa del orchestrator
- Contexto snapshot en cada mensaje

**Endpoint:** `POST /api/conversations/{id}/messages`

**Guardado en:** PostgreSQL

---

### 2. Audio Transcripciones ✅

**Se guarda:**
- Audio convertido a texto (Speech-to-Text)
- Idioma detectado
- Nombre del archivo
- ID del emprendedor
- Fecha de transcripción

**Endpoint:** `POST /api/audio/speech-to-text`

**Guardado en:** MongoDB (`audio_transcriptions`)

---

### 3. Documentos Subidos (PDF, Excel, CSV) ✅

**Se guarda:**
- Documento original
- Datos extraídos (texto, tablas, números)
- Resumen del documento
- Información clave detectada

**Endpoint:** `POST /api/upload/documents`

**Guardado en:** 
- Archivo: Sistema de archivos (`uploads/`)
- Metadata: MongoDB (`document_uploads`)

---

### 4. Perfil del Emprendedor ✅

**Se guarda:**
- Información personal extendida
- Estadísticas de uso
- Habilidades y experiencia
- Preferencias
- Logros y badges

**Endpoint:** `PUT /api/entrepreneurs/{id}/profile`

**Guardado en:** PostgreSQL (`entrepreneur_profiles`)

**Se actualiza automáticamente:**
- `total_queries` - Cada vez que hace una consulta
- `total_conversations` - Cada vez que crea una conversación
- `total_audio_queries` - Cada vez que usa audio
- `favorite_agents` - Agentes más usados

---

### 5. Emprendimientos ✅

**Se guarda:**
- Datos del negocio
- Financieros (capital, ventas, costos)
- Ubicación
- Estado de formalización
- Estructura legal

**Endpoint:** `POST /api/entrepreneurs/{id}/enterprises`

**Guardado en:** PostgreSQL (`enterprises`)

---

### 6. Comunidades y Posts ✅

**Se guarda:**
- Comunidades creadas
- Posts y discusiones
- Comentarios
- Membresía

**Endpoints:** 
- `POST /api/communities`
- `POST /api/communities/{id}/posts`

**Guardado en:** PostgreSQL (`communities`, `community_posts`, `community_comments`)

---

### 7. Políticas y Módulos ✅

**Se guarda:**
- Políticas de la app
- Módulos habilitados/deshabilitados
- Configuraciones dinámicas

**Endpoints:** 
- `POST /api/policies`
- `POST /api/modules`

**Guardado en:** PostgreSQL (`app_policies`, `app_modules`)

---

## 🔄 FLUJO COMPLETO CON GUARDADO EN BD

### Ejemplo: Usuario hace consulta por audio

#### Paso 1: Usuario graba audio

**App React Native:**
```javascript
const recording = await Audio.Recording.createAsync();
await recording.stopAndUnloadAsync();
const uri = recording.getURI();
```

#### Paso 2: Audio → Texto (se guarda en MongoDB)

```bash
POST /api/audio/speech-to-text
[audio file]
save_to_db=true  # ← Se guarda automáticamente
```

**Guardado en MongoDB:**
```javascript
{
  "entrepreneur_id": "user_001",
  "transcription": "Quiero abrir un restaurante con 20,000 Bs",
  "language": "es",
  "created_at": "2025-11-16T03:00:00"
}
```

#### Paso 3: Texto → Agentes (se guarda en PostgreSQL)

```bash
POST /api/conversations/{conversation_id}/messages
{
  "message": "Quiero abrir un restaurante con 20,000 Bs"
}
```

**Guardado en PostgreSQL:**

**Tabla `conversation_messages`:**
```sql
id: uuid
conversation_id: uuid
message: "Quiero abrir un restaurante con 20,000 Bs"
response: "Para abrir un restaurante necesitas..."
sender: "user"
intent: "FINANCIAL_ANALYSIS"
agents_used: ["financial", "regulatory", "location"]
orchestrator_response: {...}  # Respuesta completa JSON
context_snapshot: {...}  # Contexto en ese momento
created_at: timestamp
```

**Tabla `conversations` se actualiza:**
```sql
total_messages: +1
last_message_at: timestamp actual
context: {...}  # Contexto actualizado
summary: "Temas: finanzas, legal..."  # Resumen generado
```

#### Paso 4: Respuesta → Audio (opcional)

```bash
POST /api/audio/text-to-speech
{
  "text": "Para abrir un restaurante necesitas..."
}
```

**No se guarda** (es solo una conversión temporal)

---

## 📊 ESTRUCTURA DE DATOS EN BD

### PostgreSQL: `conversation_messages`

```
Columna                 | Tipo      | Descripción
------------------------|-----------|----------------------------------
id                      | UUID      | ID único del mensaje
conversation_id         | UUID      | FK a conversations
message                 | Text      | Mensaje del usuario
response                | Text      | Respuesta del agente
sender                  | String    | 'user' o 'agent'
intent                  | String    | Intención detectada
agents_used             | JSON      | ["financial", "market"]
orchestrator_response   | JSONB     | Respuesta completa del sistema
context_snapshot        | JSONB     | Contexto en ese momento
created_at              | Timestamp | Cuándo se creó
```

### MongoDB: `audio_transcriptions`

```javascript
{
  "_id": ObjectId("..."),
  "entrepreneur_id": "user_001",
  "filename": "audio_20251116_030000.mp3",
  "transcription": "Quiero abrir un restaurante...",
  "language": "es",
  "created_at": "2025-11-16T03:00:00"
}
```

### MongoDB: `document_uploads`

```javascript
{
  "_id": ObjectId("..."),
  "upload_id": "uuid",
  "user_id": "user_001",
  "filename": "presupuesto.pdf",
  "file_type": ".pdf",
  "processed_data": {
    "success": true,
    "type": "pdf",
    "text": "...",
    "tables": [...],
    "summary": {...}
  },
  "status": "processed",
  "created_at": "2025-11-16T03:00:00"
}
```

---

## 🔍 CONSULTAR DATOS GUARDADOS

### Consultar conversaciones en PostgreSQL

```powershell
docker exec -it bolivia_postgres psql -U dev_user -d bolivia_entrepreneurs
```

```sql
-- Todas las conversaciones
SELECT id, title, total_messages, created_at FROM conversations;

-- Mensajes de una conversación
SELECT message, response, agents_used, created_at 
FROM conversation_messages 
WHERE conversation_id = 'tu-uuid-aquí'
ORDER BY created_at;

-- Perfiles de emprendedor
SELECT user_id, city, total_queries, total_conversations 
FROM entrepreneur_profiles;

-- Emprendimientos
SELECT name, business_type, city, monthly_sales, is_formalized 
FROM enterprises;
```

### Consultar documentos en MongoDB

```powershell
docker exec -it bolivia_mongo mongosh
```

```javascript
use bolivia_entrepreneurs_docs

// Transcripciones de audio
db.audio_transcriptions.find().pretty()

// Documentos subidos
db.document_uploads.find().pretty()

// Contar documentos
db.audio_transcriptions.countDocuments()
db.document_uploads.countDocuments()
```

---

## 📈 ESTADÍSTICAS EN TIEMPO REAL

### Ver estadísticas del emprendedor

```bash
GET /api/entrepreneurs/{entrepreneur_id}/profile
```

**Response incluye:**
```json
{
  "total_queries": 15,
  "total_conversations": 5,
  "total_audio_queries": 3,
  "favorite_agents": ["financial", "market"],
  "enterprises": [...]
}
```

### Ver KPIs

```bash
GET /api/entrepreneurs/{entrepreneur_id}/kpis
```

**Response incluye:**
```json
{
  "financial": {
    "total_capital": 20000,
    "monthly_profit": 5000
  },
  "activity": {
    "total_conversations": 5,
    "activity_level": "high"
  },
  "overall_score": {
    "total": 75.5,
    "level": "good"
  }
}
```

---

## 🔄 ACTUALIZACIÓN AUTOMÁTICA

### Qué se actualiza automáticamente:

1. **Perfil del emprendedor:**
   - Se actualiza `total_queries` cada vez que hace una consulta
   - Se actualiza `total_conversations` al crear conversación
   - Se actualiza `favorite_agents` según uso

2. **Contexto de conversación:**
   - Se actualiza con cada mensaje
   - Se genera resumen automático
   - Se detectan entidades (montos, ciudades)

3. **Estadísticas de comunidad:**
   - Se actualiza `member_count` al unirse
   - Se actualiza `post_count` al crear post

---

## 💡 BENEFICIOS DE GUARDAR TODO

### 1. Continuidad
- El usuario puede retomar conversaciones
- No pierde contexto entre sesiones

### 2. Análisis
- Ver qué agentes se usan más
- Detectar patrones de consulta
- Mejorar el sistema

### 3. Personalización
- El sistema aprende del usuario
- Respuestas más relevantes
- Contexto acumulado

### 4. Reportes y KPIs
- Ver progreso del emprendedor
- Métricas de uso de la app
- ROI del sistema

---

## 🚀 PRÓXIMOS PASOS

1. **Verifica que Docker esté corriendo:**
   ```powershell
   docker ps
   ```

2. **Verifica el `.env`:**
   ```env
   DATABASE_URL=postgresql://dev_user:dev_password@localhost:5432/bolivia_entrepreneurs
   MONGODB_URL=mongodb://localhost:27017
   OPENAI_API_KEY=tu_key  # ← AGREGAR PARA STT
   ```

3. **Reinicia el backend:**
   ```powershell
   python start.py
   ```

4. **Prueba los endpoints:**
   ```powershell
   python test_new_endpoints.py
   ```

---

**¡Todo configurado para guardar en la base de datos!** 🎉



