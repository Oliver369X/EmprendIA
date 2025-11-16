# 🐳 CONFIGURACIÓN DOCKER - Bases de Datos

## Usar las bases de datos de Docker en lugar de locales

---

## 🎯 OBJETIVO

Configurar el backend para usar PostgreSQL, MongoDB y Redis de Docker en lugar de instalaciones locales.

---

## 📋 PASO 1: Iniciar las bases de datos de Docker

```powershell
# En la raíz del proyecto
docker-compose up -d postgres mongodb redis
```

**Verificar que estén corriendo:**

```powershell
docker ps
```

Deberías ver:
- `bolivia_postgres` (puerto 5432)
- `bolivia_mongo` (puerto 27017)
- `bolivia_redis` (puerto 6379)

---

## 📝 PASO 2: Actualizar `backend/.env`

**Cambiar las URLs de las bases de datos:**

```env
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

# Redis (Docker) - OPCIONAL
REDIS_URL=redis://localhost:6379/0
```

**Si quieres credenciales diferentes:**

Edita `docker-compose.yml`:

```yaml
postgres:
  environment:
    POSTGRES_USER: tu_usuario
    POSTGRES_PASSWORD: tu_password
    POSTGRES_DB: tu_database
```

Y luego actualiza el `.env` con esas credenciales.

---

## 🚀 PASO 3: Reiniciar el backend

```powershell
# Detener el servidor actual (Ctrl+C)

# Reiniciar
python start.py
```

**Deberías ver:**

```
✅ PostgreSQL conectado
✅ MongoDB conectado
✅ Redis conectado (o advertencia si no está configurado)
```

---

## ✅ PASO 4: Verificar que funcione

### Test 1: Verificar tablas en PostgreSQL

```powershell
# Conectar a PostgreSQL
docker exec -it bolivia_postgres psql -U dev_user -d bolivia_entrepreneurs

# Dentro de psql:
\dt  # Listar tablas

# Deberías ver las 12 tablas creadas:
# - users
# - enterprises
# - consultations
# - conversations
# - conversation_messages
# - entrepreneur_profiles
# - communities
# - community_posts
# - community_comments
# - community_members
# - app_policies
# - app_modules

\q  # Salir
```

### Test 2: Verificar MongoDB

```powershell
# Conectar a MongoDB
docker exec -it bolivia_mongo mongosh

# Dentro de mongosh:
use bolivia_entrepreneurs_docs
show collections

# Deberías ver colecciones como:
# - document_uploads
# - audio_transcriptions

exit  # Salir
```

### Test 3: Verificar Redis

```powershell
# Conectar a Redis
docker exec -it bolivia_redis redis-cli

# Dentro de redis-cli:
ping  # Debería responder PONG

exit  # Salir
```

---

## 📊 DATOS QUE SE GUARDAN EN CADA DB

### PostgreSQL (Datos Estructurados)

1. **users** - Usuarios del sistema
2. **enterprises** - Emprendimientos
3. **consultations** - Consultas/conversaciones
4. **conversations** - Conversaciones persistentes
5. **conversation_messages** - Mensajes de conversaciones
6. **entrepreneur_profiles** - Perfiles extendidos
7. **communities** - Comunidades
8. **community_posts** - Posts en comunidades
9. **community_comments** - Comentarios en posts
10. **community_members** - Membresía en comunidades
11. **app_policies** - Políticas de la app
12. **app_modules** - Módulos dinámicos

### MongoDB (Documentos No Estructurados)

1. **document_uploads** - Documentos subidos (PDF, Excel, CSV)
2. **audio_transcriptions** - Transcripciones de audio a texto
3. **embeddings** - Embeddings para búsqueda (futuro)
4. **logs** - Logs del sistema (opcional)

### Redis (Caché - Opcional)

1. Caché de consultas frecuentes
2. Sesiones de usuario
3. Rate limiting
4. Datos temporales

---

## 🔄 MIGRACIÓN DE DATOS EXISTENTES

Si tienes datos en PostgreSQL local y quieres migrarlos a Docker:

```powershell
# 1. Exportar datos locales
pg_dump -U tu_usuario -d bolivia_entrepreneurs > backup.sql

# 2. Importar a Docker
docker exec -i bolivia_postgres psql -U dev_user -d bolivia_entrepreneurs < backup.sql
```

---

## 🛑 DETENER LAS BASES DE DATOS

```powershell
# Detener todo
docker-compose down

# Detener sin borrar datos
docker-compose stop
```

---

## 🗑️ LIMPIAR DATOS (RESETEAR)

```powershell
# Detener y borrar todo (incluyendo volúmenes de datos)
docker-compose down -v

# Volver a iniciar (bases de datos limpias)
docker-compose up -d postgres mongodb redis
```

---

## ⚙️ CONFIGURACIÓN AVANZADA

### Cambiar puertos (si ya tienes DBs locales)

Edita `docker-compose.yml`:

```yaml
postgres:
  ports:
    - "5433:5432"  # Usar 5433 en lugar de 5432

mongodb:
  ports:
    - "27018:27017"  # Usar 27018 en lugar de 27017

redis:
  ports:
    - "6380:6379"  # Usar 6380 en lugar de 6379
```

Y actualiza el `.env`:

```env
DATABASE_URL=postgresql://dev_user:dev_password@localhost:5433/bolivia_entrepreneurs
POSTGRES_PORT=5433

MONGODB_URL=mongodb://localhost:27018

REDIS_URL=redis://localhost:6380/0
```

---

## 📈 MONITOREO

### Ver logs de las bases de datos

```powershell
# PostgreSQL
docker logs bolivia_postgres -f

# MongoDB
docker logs bolivia_mongo -f

# Redis
docker logs bolivia_redis -f
```

### Ver uso de recursos

```powershell
docker stats
```

---

## 🐛 TROUBLESHOOTING

### Error: "Port already in use"

**Solución 1:** Detener el servicio local

```powershell
# Detener PostgreSQL local (Windows)
net stop postgresql-x64-15

# Detener MongoDB local
net stop MongoDB
```

**Solución 2:** Cambiar puertos en `docker-compose.yml` (ver arriba)

### Error: "Connection refused"

1. Verificar que los contenedores estén corriendo:
   ```powershell
   docker ps
   ```

2. Verificar que el `.env` tenga `localhost` (no `127.0.0.1`):
   ```env
   DATABASE_URL=postgresql://dev_user:dev_password@localhost:5432/bolivia_entrepreneurs
   ```

3. Reiniciar contenedores:
   ```powershell
   docker-compose restart postgres mongodb redis
   ```

### Error: "Authentication failed"

Verificar credenciales en `docker-compose.yml` y `.env` coincidan exactamente.

---

## ✅ CHECKLIST

- [ ] Docker Desktop instalado y corriendo
- [ ] `docker-compose up -d postgres mongodb redis` ejecutado
- [ ] `docker ps` muestra los 3 contenedores corriendo
- [ ] `backend/.env` actualizado con URLs de Docker
- [ ] Backend reiniciado
- [ ] Logs muestran "✅ PostgreSQL conectado", "✅ MongoDB conectado"
- [ ] Tablas creadas en PostgreSQL (`\dt` en psql)

---

**¡Listo! Ahora tu backend usa las bases de datos de Docker.** 🎉



