# ⚡ SUBIR A GITHUB - GUÍA RÁPIDA

## Opción 1: Script Automático (FÁCIL) ✅

```powershell
# Ejecutar script
.\subir_a_github.ps1
```

El script te guiará paso a paso.

---

## Opción 2: Manual (PASO A PASO)

### 1. Crear repositorio en GitHub

1. Ir a: https://github.com/new
2. Nombre: `bolivia-emprendedores`
3. **NO** marcar README, .gitignore, o licencia
4. Click "Create repository"

---

### 2. En tu computadora

```powershell
# Ir a la raíz del proyecto
cd "D:\oliver\Actividades\hackathones\innova cainco"

# Inicializar git
git init

# Agregar archivos (el .gitignore ya protege .env)
git add .

# Verificar que NO aparezca backend\.env
git status

# Si aparece .env, ejecutar:
# git reset backend\.env

# Crear commit
git commit -m "Initial commit: Sistema completo multi-agente"

# Conectar con GitHub (reemplaza TU_USUARIO y TU_REPO)
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git

# Subir
git branch -M main
git push -u origin main
```

---

## 🔒 SEGURIDAD

### ✅ El `.gitignore` ya protege:

- ❌ `backend/.env` - NO se subirá
- ❌ `venv/` - NO se subirá
- ❌ `node_modules/` - NO se subirá
- ❌ `logs/` - NO se subirá
- ❌ `uploads/` - NO se subirá

### ✅ SÍ se subirá:

- ✅ `backend/` (código)
- ✅ `web/` (código)
- ✅ `mobile/` (código)
- ✅ `env.example` (sin keys)
- ✅ `README.md`
- ✅ `docker-compose.yml`
- ✅ `requirements.txt`

---

## 📦 QUÉ SUBIR

### ✅ TODO EN UNO (Recomendado)

```
bolivia-emprendedores/
├── backend/      ✅
├── web/          ✅
├── mobile/       ✅
└── docs/         ✅
```

**Ventajas:**
- Un solo repositorio
- Fácil de clonar
- Todo relacionado junto

---

## 🚨 VERIFICAR ANTES DE SUBIR

```powershell
# Ver qué se va a subir
git status

# Si ves backend\.env, NO CONTINUAR
# Ejecutar: git reset backend\.env
```

---

## ✅ DESPUÉS DE SUBIR

1. **Verificar en GitHub:**
   - Ir a tu repositorio
   - Verificar que NO hay `backend/.env`
   - Verificar que hay `env.example`

2. **Agregar descripción:**
   - Click en "About"
   - Descripción: "Sistema multi-agente de asesoría para emprendedores bolivianos"
   - Topics: `fastapi`, `react-native`, `nextjs`, `ai`, `bolivia`

---

## 🎯 COMANDOS RÁPIDOS

```powershell
# Todo en uno
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/USUARIO/REPO.git
git push -u origin main
```

---

**¡Listo! El `.gitignore` ya protege tus API keys.** 🔒



