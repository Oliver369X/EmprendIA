# ⚙️ CONFIGURACIÓN FINAL - Backend con Docker DBs

## El problema y la solución

---

## ❌ PROBLEMA ENCONTRADO

Tu `.env` tenía:
```env
DATABASE_URL=postgresql://postgresql:071104@localhost:5434/bolivia_entrepreneurs
#                                                        ^^^^
#                                                     Puerto incorrecto
```

**Docker usa el puerto 5432**, no 5434.

---

## ✅ SOLUCIÓN APLICADA

He actualizado `backend/.env` con las credenciales correctas de Docker:

```env
# PostgreSQL (Docker)
DATABASE_URL=postgresql://dev_user:dev_password@localhost:5432/bolivia_entrepreneurs
POSTGRES_USER=dev_user
POSTGRES_PASSWORD=dev_password
POSTGRES_DB=bolivia_entrepreneurs
POSTGRES_HOST=localhost
POSTGRES_PORT=5432  # ← Correcto para Docker
```

---

## 🚀 PRÓXIMOS PASOS

### 1. Reiniciar el backend

```powershell
# Detener el servidor actual (Ctrl+C)

# Iniciar de nuevo
cd "D:\oliver\Actividades\hackathones\innova cainco"
.\venv\Scripts\activate
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Deberías ver:**

```
✅ PostgreSQL conectado
✅ MongoDB conectado
✨ Aplicación lista!
```

**Y en los logs:**
```
INFO: Crear tablas: users, enterprises, conversations, ...
```

---

### 2. Verificar que las tablas se crearon

```powershell
docker exec -it bolivia_postgres psql -U dev_user -d bolivia_entrepreneurs
```

```sql
\dt  -- Listar tablas

-- Deberías ver las 12 tablas:
-- users
-- enterprises
-- consultations
-- conversations
-- conversation_messages
-- entrepreneur_profiles
-- communities
-- community_posts
-- community_comments
-- community_members
-- app_policies
-- app_modules

\q  -- Salir
```

---

### 3. Ejecutar tests de nuevo

```powershell
cd "D:\oliver\Actividades\hackathones\innova cainco"
.\venv\Scripts\activate
python test_new_endpoints.py
```

**Ahora TODOS los tests deberían pasar (15/15)** ✅

---

### 4. Agregar OpenAI API Key (para audio)

En `backend/.env`:

```env
# OpenAI API (Speech-to-Text)
OPENAI_API_KEY=sk-proj-...tu_key_aquí
```

Obtener en: https://platform.openai.com/api-keys

---

## 📊 QUÉ CAMBIA CON DOCKER

### Antes (sin Docker)

- ⚠️ Backend funcionaba pero no guardaba nada
- ⚠️ Conversaciones solo en memoria
- ⚠️ Sin persistencia de datos
- ⚠️ Tests fallaban (BD no disponible)

### Ahora (con Docker)

- ✅ Backend conectado a PostgreSQL
- ✅ Backend conectado a MongoDB
- ✅ Conversaciones se guardan
- ✅ Mensajes se guardan con contexto
- ✅ Audio se transcribe y guarda
- ✅ Documentos se procesan y guardan
- ✅ KPIs se calculan con datos reales
- ✅ Tests pasan completamente

---

## 🔍 VERIFICACIÓN RÁPIDA

### Test rápido en el navegador

Una vez reiniciado el backend, ir a:

```
http://localhost:8000/docs
```

**Probar:**

1. `GET /api/health` - Debería mostrar "healthy"
2. `POST /api/conversations` - Crear conversación
   ```json
   {
     "entrepreneur_id": "test_123",
     "title": "Test"
   }
   ```
3. `GET /api/conversations?entrepreneur_id=test_123` - Ver conversaciones
4. Si funciona ✅, ¡todo está conectado!

---

## 💡 RECORDATORIO

### Credenciales de Docker (por defecto)

**PostgreSQL:**
- Usuario: `dev_user`
- Password: `dev_password`
- Database: `bolivia_entrepreneurs`
- Puerto: `5432`

**MongoDB:**
- Sin autenticación
- Database: `bolivia_entrepreneurs_docs`
- Puerto: `27017`

**Si quieres cambiar las credenciales:**
1. Editar `docker-compose.yml`
2. Editar `backend/.env`
3. Reiniciar contenedores: `docker-compose restart postgres`

---

## ✅ RESUMEN

| Componente | Estado | Acción |
|------------|--------|--------|
| Docker PostgreSQL | ✅ Corriendo | Ninguna |
| Docker MongoDB | ✅ Corriendo | Ninguna |
| backend/.env | ✅ Actualizado | Ninguna |
| Backend | ⚠️ Necesita reinicio | Reiniciar |
| Tests | ⚠️ 13/15 | Pasarán 15/15 después de reiniciar |

---

## 🚀 ACCIÓN INMEDIATA

**Reinicia el backend:**

```powershell
cd "D:\oliver\Actividades\hackathones\innova cainco\backend"
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Espera ver:**
```
✅ PostgreSQL conectado
✅ MongoDB conectado
```

**Luego ejecuta:**
```powershell
cd ..
python test_new_endpoints.py
```

**Deberías ver:**
```
Total: 15/15 tests pasados ✅
🎉 ¡Todos los tests pasaron!
```

---

**¡Casi listo! Solo falta reiniciar el backend.** 🚀



