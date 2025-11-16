# 🐳 CÓMO USAR LAS BASES DE DATOS DE DOCKER

## Guía Rápida para Conectar el Backend a Docker

---

## ✅ PASO 1: Iniciar las bases de datos

```powershell
# Ya están corriendo ✅
docker-compose up -d postgres mongodb
```

**Verificar:**

```powershell
docker ps
```

Deberías ver:
- `bolivia_postgres` - PostgreSQL (puerto 5432)
- `bolivia_mongo` - MongoDB (puerto 27017)

---

## ✅ PASO 2: Configurar `backend/.env`

**Tu archivo `.env` debe tener:**

```env
# ===================================
# API KEYS
# ===================================
GEMINI_API_KEY=tu_api_key_real

# ElevenLabs (Text-to-Speech)
ELEVENLABS_API_KEY=tu_api_key_real

# OpenAI (Speech-to-Text con Whisper)
OPENAI_API_KEY=tu_api_key_real  # ← AGREGAR ESTA

# ===================================
# DATABASE CONFIGURATION (DOCKER)
# ===================================

# PostgreSQL (Docker)
DATABASE_URL=postgresql://dev_user:dev_password@localhost:5432/bolivia_entrepreneurs
POSTGRES_USER=dev_user
POSTGRES_PASSWORD=dev_password
POSTGRES_DB=bolivia_entrepreneurs
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# MongoDB (Docker)
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB=bolivia_entrepreneurs_docs

# Redis (Docker) - OPCIONAL (puedes dejarlo vacío)
REDIS_URL=redis://localhost:6379/0
# O dejarlo vacío:
# REDIS_URL=

# ===================================
# OTRAS CONFIGURACIONES
# ===================================
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
```

---

## ✅ PASO 3: Reiniciar el backend

```powershell
# Detener el servidor actual (Ctrl+C)

# Reiniciar
cd "D:\oliver\Actividades\hackathones\innova cainco"
.\venv\Scripts\activate
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Deberías ver en los logs:**

```
✅ PostgreSQL conectado
✅ MongoDB conectado
✅ Redis conectado (o advertencia si no está configurado)
✨ Aplicación lista!
```

**Y las 12 tablas se crearán automáticamente en PostgreSQL:**
- users
- enterprises
- consultations
- conversations
- conversation_messages
- entrepreneur_profiles
- communities
- community_posts
- community_comments
- community_members
- app_policies
- app_modules

---

## 📊 QUÉ SE GUARDA EN CADA BASE DE DATOS

### PostgreSQL (Datos Estructurados)

✅ **AHORA SE GUARDA TODO:**

1. **Usuarios** - Registro, login, perfil
2. **Conversaciones** - Todas las conversaciones con contexto
3. **Mensajes** - Todos los mensajes de cada conversación
4. **Emprendimientos** - Datos de negocios
5. **Perfiles de Emprendedor** - Estadísticas, preferencias, logros
6. **Comunidades** - Comunidades, posts, comentarios
7. **Políticas y Módulos** - Configuración dinámica de la app

### MongoDB (Documentos No Estructurados)

✅ **AHORA SE GUARDA TODO:**

1. **Documentos Subidos** - PDF, Excel, CSV procesados
2. **Transcripciones de Audio** - Audio convertido a texto
3. **Logs y Auditoría** - Logs del sistema

### Redis (Caché - Opcional)

- Caché de consultas frecuentes
- Sesiones temporales
- Rate limiting

---

## 🔍 VERIFICAR QUE FUNCIONA

### Test 1: Crear conversación

```bash
POST http://localhost:8000/api/conversations
{
  "entrepreneur_id": "test_user_123",
  "title": "Mi primera conversación"
}
```

**Debería retornar:**
```json
{
  "id": "uuid-generado",
  "title": "Mi primera conversación",
  "total_messages": 0
}
```

### Test 2: Enviar mensaje

```bash
POST http://localhost:8000/api/conversations/{conversation_id}/messages
{
  "message": "Quiero abrir un restaurante con 20,000 Bs"
}
```

**Debería retornar:**
```json
{
  "id": "message-uuid",
  "response": "Para abrir un restaurante...",
  "agents_used": ["financial", "regulatory", "location"],
  "context": {...}
}
```

### Test 3: Verificar en PostgreSQL

```powershell
docker exec -it bolivia_postgres psql -U dev_user -d bolivia_entrepreneurs

# Dentro de psql:
SELECT COUNT(*) FROM conversations;
SELECT COUNT(*) FROM conversation_messages;
SELECT * FROM conversations LIMIT 5;

\q
```

### Test 4: Subir audio

```bash
POST http://localhost:8000/api/audio/speech-to-text
[archivo de audio]
language=es
save_to_db=true
```

**Debería transcribir y guardar en MongoDB**

### Test 5: Verificar en MongoDB

```powershell
docker exec -it bolivia_mongo mongosh

# Dentro de mongosh:
use bolivia_entrepreneurs_docs
db.audio_transcriptions.find().pretty()

exit
```

---

## 🛠️ COMANDOS ÚTILES

### Iniciar bases de datos

```powershell
docker-compose up -d postgres mongodb redis
```

### Detener bases de datos

```powershell
docker-compose stop
```

### Ver logs de bases de datos

```powershell
# PostgreSQL
docker logs bolivia_postgres -f

# MongoDB
docker logs bolivia_mongo -f
```

### Reiniciar bases de datos

```powershell
docker-compose restart postgres mongodb
```

### Limpiar datos (RESETEAR TODO)

```powershell
# CUIDADO: Esto borra TODOS los datos
docker-compose down -v
docker-compose up -d postgres mongodb
```

---

## 🔧 CREDENCIALES POR DEFECTO

### PostgreSQL
- Usuario: `dev_user`
- Password: `dev_password`
- Database: `bolivia_entrepreneurs`
- Puerto: `5432`

### MongoDB
- Sin autenticación por defecto
- Database: `bolivia_entrepreneurs_docs`
- Puerto: `27017`

### Redis
- Sin autenticación por defecto
- Puerto: `6379`

**Para cambiar credenciales:** Edita `docker-compose.yml` y `backend/.env`

---

## ✅ CHECKLIST FINAL

- [x] Docker Desktop instalado y corriendo
- [x] `docker-compose up -d postgres mongodb` ejecutado
- [x] Contenedores corriendo (`docker ps`)
- [ ] `backend/.env` actualizado con URLs de Docker
- [ ] OpenAI API key agregada (para STT)
- [ ] Backend reiniciado
- [ ] Logs muestran "✅ PostgreSQL conectado"
- [ ] Tablas creadas automáticamente

---

## 🚀 PRÓXIMO PASO

**Agregar OpenAI API key en `backend/.env`:**

```env
OPENAI_API_KEY=sk-proj-...tu_key_aquí
```

Obtener en: https://platform.openai.com/api-keys

**Luego reiniciar el backend.**

---

**¡Las DBs de Docker están listas y el backend puede usarlas!** 🎉



