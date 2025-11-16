# 📤 RESUMEN: QUÉ SUBIR A GITHUB

## ✅ RECOMENDACIÓN: TODO EN UN SOLO REPOSITORIO

---

## 📦 ESTRUCTURA A SUBIR

```
bolivia-emprendedores/          ← Nombre del repo
│
├── 📁 backend/                 ✅ SUBIR TODO
│   ├── main.py
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── database/
│   ├── config.py
│   ├── requirements.txt
│   └── .env.example          ✅ (sin keys reales)
│
├── 📁 web/                     ✅ SUBIR TODO
│   ├── src/
│   ├── package.json
│   ├── next.config.js
│   └── README.md
│
├── 📁 mobile/                  ✅ SUBIR TODO
│   ├── src/
│   ├── App.js
│   ├── package.json
│   └── README.md
│
├── 📄 docker-compose.yml       ✅ SUBIR
├── 📄 requirements.txt         ✅ SUBIR
├── 📄 env.example              ✅ SUBIR (sin keys)
├── 📄 .gitignore              ✅ SUBIR (ya creado)
├── 📄 README.md               ✅ SUBIR (ya creado)
└── 📄 *.md                    ✅ SUBIR (documentación)
```

---

## ❌ NO SUBIR (protegido por .gitignore)

```
❌ backend/.env              (tiene API keys)
❌ .env
❌ venv/                     (entorno virtual)
❌ node_modules/             (dependencias)
❌ logs/                     (archivos de log)
❌ uploads/                  (archivos subidos)
❌ *.db                      (bases de datos)
❌ postgres_data/            (datos de Docker)
❌ mongodb_data/             (datos de Docker)
```

---

## 🚀 COMANDOS PARA SUBIR

### Opción 1: Script Automático

```powershell
.\subir_a_github.ps1
```

### Opción 2: Manual

```powershell
# 1. Inicializar
git init

# 2. Agregar archivos
git add .

# 3. Verificar (NO debe aparecer backend\.env)
git status

# 4. Commit
git commit -m "Initial commit: Sistema completo"

# 5. Conectar con GitHub
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git

# 6. Subir
git push -u origin main
```

---

## 🔒 VERIFICACIÓN DE SEGURIDAD

### Antes de subir, verificar:

```powershell
# Ver qué se va a subir
git status

# Si ves backend\.env, ejecutar:
git reset backend\.env
```

**El `.gitignore` ya está configurado para proteger:**
- ✅ `.env` files
- ✅ `venv/`
- ✅ `node_modules/`
- ✅ `logs/`
- ✅ `uploads/`

---

## 📋 CHECKLIST

- [x] ✅ `.gitignore` creado y configurado
- [x] ✅ `README.md` creado
- [x] ✅ `env.example` existe (sin keys)
- [ ] ⚠️ Verificar que `backend/.env` NO está en staging
- [ ] ⚠️ Crear repositorio en GitHub
- [ ] ⚠️ Ejecutar comandos git

---

## 🎯 RESPUESTA DIRECTA

**¿Solo backend o todo?**

**✅ TODO** (backend + web + mobile)

**Razones:**
1. Un solo repositorio es más fácil
2. Todo está relacionado
3. Docker Compose funciona mejor
4. Un solo lugar para clonar

**¿Qué evitar subir?**

**❌ NUNCA:**
- `backend/.env` (tiene API keys)
- `venv/` (entorno virtual)
- `node_modules/` (dependencias)
- `logs/` (archivos de log)

**✅ SÍ:**
- Todo el código fuente
- Archivos de configuración
- Documentación
- `env.example` (sin keys)

---

## 📖 DOCUMENTACIÓN CREADA

1. `COMO_SUBIR_A_GITHUB.md` - Guía completa
2. `QUICK_GITHUB.md` - Guía rápida
3. `subir_a_github.ps1` - Script automático
4. `.gitignore` - Protección de archivos sensibles
5. `README.md` - Documentación principal

---

**¡Todo listo para subir a GitHub!** 🚀

**Ejecuta:** `.\subir_a_github.ps1` para guía paso a paso.



