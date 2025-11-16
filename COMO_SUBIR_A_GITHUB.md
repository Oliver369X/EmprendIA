# 📤 CÓMO SUBIR A GITHUB

## Guía paso a paso para subir el proyecto

---

## 🎯 OPCIONES

### Opción 1: Todo en un solo repositorio (RECOMENDADO) ✅

**Ventajas:**
- Todo en un lugar
- Fácil de clonar
- Un solo repositorio para mantener

**Estructura:**
```
bolivia-emprendedores/
├── backend/
├── web/
├── mobile/
├── docker-compose.yml
└── README.md
```

### Opción 2: Repositorios separados

**Backend:**
```
bolivia-emprendedores-backend/
└── backend/
```

**Frontend Web:**
```
bolivia-emprendedores-web/
└── web/
```

**Frontend Mobile:**
```
bolivia-emprendedores-mobile/
└── mobile/
```

---

## ✅ RECOMENDACIÓN: TODO EN UNO

**Razones:**
1. Más fácil de mantener
2. Un solo lugar para todo
3. Docker Compose funciona mejor
4. Documentación centralizada

---

## 📋 PASO A PASO

### Paso 1: Crear repositorio en GitHub

1. Ir a: https://github.com/new
2. Nombre: `bolivia-emprendedores` (o el que prefieras)
3. Descripción: "Sistema multi-agente de asesoría para emprendedores bolivianos"
4. Público o Privado (tu elección)
5. **NO** inicializar con README, .gitignore, o licencia
6. Click "Create repository"

---

### Paso 2: Inicializar Git localmente

```powershell
# En la raíz del proyecto
cd "D:\oliver\Actividades\hackathones\innova cainco"

# Inicializar git
git init

# Agregar archivo .gitignore (ya está creado)
# Verificar que existe
ls .gitignore
```

---

### Paso 3: Agregar archivos

```powershell
# Agregar todos los archivos (excepto los del .gitignore)
git add .

# Ver qué se va a subir (opcional)
git status
```

**IMPORTANTE:** El `.gitignore` ya está configurado para:
- ✅ NO subir `.env` (tiene API keys)
- ✅ NO subir `venv/` (entorno virtual)
- ✅ NO subir `node_modules/` (dependencias)
- ✅ NO subir `logs/` (archivos de log)
- ✅ NO subir `uploads/` (archivos subidos)

---

### Paso 4: Primer commit

```powershell
git commit -m "Initial commit: Sistema multi-agente completo

- Backend FastAPI con 50 endpoints
- 5 agentes especializados
- Frontend web (Next.js)
- Frontend mobile (React Native)
- Docker Compose para bases de datos
- Sistema de audio (TTS/STT)
- Procesamiento de documentos
- KPIs y métricas"
```

---

### Paso 5: Conectar con GitHub

```powershell
# Agregar remote (reemplaza TU_USUARIO y TU_REPO)
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git

# Verificar
git remote -v
```

---

### Paso 6: Subir código

```powershell
# Subir a GitHub
git branch -M main
git push -u origin main
```

---

## 🔒 SEGURIDAD - Qué NO subir

### ❌ NUNCA subir:

1. **Archivos `.env`** - Tienen API keys
   ```
   backend/.env
   .env
   .env.local
   ```

2. **Entornos virtuales**
   ```
   venv/
   env/
   .venv
   ```

3. **Node modules**
   ```
   node_modules/
   web/node_modules/
   mobile/node_modules/
   ```

4. **Logs y datos**
   ```
   logs/
   *.log
   uploads/
   ```

5. **Bases de datos**
   ```
   *.db
   *.sqlite
   postgres_data/
   ```

### ✅ SÍ subir:

1. **Código fuente**
   ```
   backend/
   web/src/
   mobile/src/
   ```

2. **Archivos de configuración**
   ```
   requirements.txt
   package.json
   docker-compose.yml
   env.example  ← Ejemplo sin keys
   ```

3. **Documentación**
   ```
   README.md
   *.md (documentación)
   ```

---

## 📝 VERIFICAR ANTES DE SUBIR

### Comando útil:

```powershell
# Ver qué archivos se van a subir
git status

# Ver archivos ignorados
git status --ignored

# Ver diferencias
git diff
```

**Asegúrate de que NO aparezcan:**
- ❌ `.env`
- ❌ `venv/`
- ❌ `node_modules/`
- ❌ `logs/`

---

## 🔄 ACTUALIZACIONES FUTURAS

### Después de hacer cambios:

```powershell
# Ver cambios
git status

# Agregar cambios
git add .

# Commit
git commit -m "Descripción de los cambios"

# Subir
git push
```

---

## 🌿 RAMAS (BRANCHES)

### Crear rama para desarrollo:

```powershell
# Crear rama
git checkout -b desarrollo

# Trabajar en la rama
# ... hacer cambios ...

# Subir rama
git push -u origin desarrollo

# Volver a main
git checkout main
```

---

## 📋 ESTRUCTURA RECOMENDADA EN GITHUB

```
bolivia-emprendedores/
├── .gitignore          ✅
├── README.md           ✅
├── docker-compose.yml  ✅
├── requirements.txt   ✅
├── env.example         ✅
├── backend/            ✅
│   ├── .env.example   ✅ (sin keys)
│   ├── main.py        ✅
│   ├── models/        ✅
│   ├── routes/        ✅
│   └── services/      ✅
├── web/                ✅
│   ├── package.json   ✅
│   ├── src/           ✅
│   └── .env.local.example  ✅
└── mobile/             ✅
    ├── package.json   ✅
    └── src/           ✅
```

---

## 🚨 SI ACCIDENTALMENTE SUBISTE API KEYS

### Opción 1: Rotar las keys

1. Ir a las plataformas (Google AI, ElevenLabs, OpenAI)
2. Revocar las keys expuestas
3. Generar nuevas keys
4. Actualizar `.env` local

### Opción 2: Eliminar del historial (avanzado)

```powershell
# CUIDADO: Esto reescribe el historial
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch backend/.env" \
  --prune-empty --tag-name-filter cat -- --all

# Forzar push (cuidado)
git push origin --force --all
```

**Mejor:** Rotar las keys (Opción 1) es más seguro.

---

## 📦 ARCHIVOS OPCIONALES PARA SUBIR

### Puedes incluir (opcional):

- `test_new_endpoints.py` - Tests
- `verify_db_connection.py` - Scripts de verificación
- Documentación `.md` - Guías

### No incluir:

- Datos de prueba
- Archivos grandes (> 100MB)
- Binarios compilados

---

## ✅ CHECKLIST ANTES DE SUBIR

- [ ] `.gitignore` configurado correctamente
- [ ] No hay archivos `.env` en el staging
- [ ] `env.example` existe (sin keys reales)
- [ ] `venv/` no está incluido
- [ ] `node_modules/` no está incluido
- [ ] `logs/` no está incluido
- [ ] README.md actualizado
- [ ] Código comentado y limpio

---

## 🎯 COMANDOS RÁPIDOS

```powershell
# Inicializar
git init
git add .
git commit -m "Initial commit"

# Conectar con GitHub
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git

# Subir
git push -u origin main

# Verificar
git log
git status
```

---

## 📖 DOCUMENTACIÓN EN GITHUB

### README.md principal

Ya está creado con:
- Descripción del proyecto
- Instrucciones de instalación
- Estructura del proyecto
- Endpoints principales

### Otros archivos .md

Puedes subirlos todos:
- `ARQUITECTURA_MULTI_AGENTE.md`
- `MEJORAS_FINALES.md`
- `CONFIGURACION_DOCKER_DBS.md`
- etc.

---

## 🔗 DESPUÉS DE SUBIR

### Agregar descripción en GitHub:

1. Ir a tu repositorio en GitHub
2. Click en "About" (lado derecho)
3. Agregar:
   - Descripción: "Sistema multi-agente de asesoría para emprendedores bolivianos"
   - Website: (si tienes)
   - Topics: `fastapi`, `react-native`, `nextjs`, `ai`, `bolivia`, `emprendedores`

### Agregar badges (opcional):

En el README.md puedes agregar:

```markdown
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
```

---

## ✅ RESUMEN

**Para subir TODO (recomendado):**

```powershell
cd "D:\oliver\Actividades\hackathones\innova cainco"
git init
git add .
git commit -m "Initial commit: Sistema completo"
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git
git push -u origin main
```

**El `.gitignore` ya está configurado para proteger tus API keys.** 🔒

---

**¡Listo para subir a GitHub!** 🚀



