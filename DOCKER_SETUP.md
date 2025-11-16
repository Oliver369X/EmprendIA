# 🐳 Docker Setup - EmprendIA Backend

## ✅ Problemas Resueltos

### 1. Archivo `.dockerignore` Creado
Ahora Docker NO copiará:
- ❌ `venv/` (2GB+)
- ❌ `node_modules/` (cientos de MB)
- ❌ `.git/` (historial)
- ❌ Archivos temporales

**Resultado**: Build mucho más rápido ⚡

### 2. `version` Eliminado de `docker-compose.yml`
- ✅ Warning eliminado
- ✅ Compatible con Docker Compose v2+

### 3. Variables de Entorno Faltantes

---

## 🔧 Configurar Variables de Entorno

### Paso 1: Crear archivo `.env`

Crea un archivo `.env` en la raíz del proyecto:

```bash
# En PowerShell
New-Item -Path ".env" -ItemType File -Force
notepad .env
```

### Paso 2: Pegar este contenido:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres123@db:5432/emprend_ia
POSTGRES_DB=emprend_ia
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres123

# API Keys (IMPORTANTES - Reemplaza con tus claves reales)
CLAUDE_API_KEY=sk-ant-api03-TU-CLAVE-AQUI
ELEVENLABS_API_KEY=TU-CLAVE-AQUI

# Security
SECRET_KEY=tu-secret-key-muy-seguro-cambiar-en-produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Environment
ENVIRONMENT=development

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:19000,http://10.0.2.2:8000

# Logging
LOG_LEVEL=info
```

### Paso 3: Reemplaza las claves

**CLAUDE_API_KEY**: 
- Obtén en: https://console.anthropic.com/
- Formato: `sk-ant-api03-...`

**ELEVENLABS_API_KEY** (opcional):
- Obtén en: https://elevenlabs.io/
- Solo necesario si usas funciones de audio

**SECRET_KEY**:
- Genera uno seguro:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(32))"
  ```

---

## 🚀 Ejecutar Docker

### Opción 1: Sin Nginx (Desarrollo)

```bash
# Iniciar solo backend y DB
docker-compose up backend db
```

### Opción 2: Completo (Producción)

```bash
# Iniciar todo
docker-compose up
```

### Opción 3: En Background

```bash
# Modo detached
docker-compose up -d
```

---

## 📊 Ver Logs

```bash
# Ver logs de todos los servicios
docker-compose logs -f

# Ver logs solo del backend
docker-compose logs -f backend

# Ver logs de la base de datos
docker-compose logs -f db
```

---

## 🛑 Detener Servicios

```bash
# Detener y eliminar contenedores
docker-compose down

# Detener y eliminar TODO (incluyendo volúmenes)
docker-compose down -v
```

---

## 🔍 Verificar Estado

```bash
# Ver contenedores corriendo
docker-compose ps

# Ver logs en tiempo real
docker-compose logs -f backend
```

---

## 🐛 Troubleshooting

### Error: "Variables not set"

**Problema**: `.env` no existe o está mal configurado

**Solución**:
1. Verifica que `.env` esté en la raíz del proyecto
2. Verifica que tenga las variables necesarias
3. NO pongas comillas en los valores

### Error: "Port already in use"

**Problema**: Puerto 8000, 5432, o 6379 ya está en uso

**Solución**:
```bash
# En PowerShell
# Ver qué está usando el puerto
netstat -ano | findstr :8000

# Detener servicios locales
docker-compose down
```

### Error: "Cannot connect to Docker daemon"

**Problema**: Docker Desktop no está corriendo

**Solución**:
1. Abre Docker Desktop
2. Espera a que inicie completamente
3. Intenta de nuevo

### Error: "failed to solve"

**Problema**: Problemas con el build

**Solución**:
```bash
# Rebuild desde cero
docker-compose build --no-cache
docker-compose up
```

---

## 📝 Archivos Importantes

| Archivo | Descripción |
|---------|-------------|
| `.env` | Variables de entorno (NO subir a Git) |
| `.dockerignore` | Archivos a excluir del build |
| `Dockerfile` | Instrucciones para construir la imagen |
| `docker-compose.yml` | Orquestación de servicios |

---

## ⚡ Comandos Útiles

```bash
# Rebuild y restart
docker-compose up --build

# Ver recursos usados
docker stats

# Limpiar todo
docker system prune -a

# Acceder al contenedor
docker exec -it emprend-ia-backend bash
```

---

## 🎯 Verificar Instalación

Una vez que Docker esté corriendo:

```bash
# Verificar API
curl http://localhost:8000/health

# O abre en el navegador
# http://localhost:8000/docs
```

Deberías ver la documentación interactiva de la API (Swagger UI).

---

## 📦 Servicios Incluidos

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| **backend** | 8000 | API FastAPI |
| **db** | 5432 | PostgreSQL |
| **redis** | 6379 | Cache |
| **nginx** | 80, 443 | Reverse proxy |

---

## 🔐 Seguridad

### Para Desarrollo Local:
- ✅ Usa passwords simples en `.env`
- ✅ No expongas puertos innecesarios

### Para Producción:
- ⚠️ Cambia TODAS las passwords
- ⚠️ Usa secrets de Docker
- ⚠️ Configura SSL/TLS
- ⚠️ Limita acceso a puertos

---

## 📚 Documentación Adicional

- [Docker Docs](https://docs.docker.com/)
- [Docker Compose Docs](https://docs.docker.com/compose/)
- [FastAPI + Docker](https://fastapi.tiangolo.com/deployment/docker/)

---

**Estado**: ✅ **CONFIGURADO**

Ahora puedes ejecutar:

```bash
docker-compose up
```

¡Y tu backend estará corriendo en http://localhost:8000! 🎉

