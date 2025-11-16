# 🚀 INICIO RÁPIDO - Sistema Multi-Agente Bolivia

## ¡Tu Backend Está Listo! Comencemos

---

## ⚡ 3 PASOS PARA INICIAR (5 minutos)

### PASO 1️⃣: Obtén tu Gemini API Key (2 min)

1. **Abre tu navegador** y ve a:
   ```
   https://makersuite.google.com/app/apikey
   ```

2. **Inicia sesión** con tu cuenta de Google

3. **Click en "Get API Key"** → "Create API key"

4. **Copia el key** que aparece (se ve así: `AIzaSyD...xyz123`)

---

### PASO 2️⃣: Configura el Proyecto (2 min)

1. **Abre PowerShell** en la carpeta del proyecto

2. **Crea el entorno virtual:**
   ```powershell
   python -m venv venv
   ```

3. **Activa el entorno:**
   ```powershell
   .\venv\Scripts\activate
   ```
   
   Si da error de permisos:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

4. **Instala las dependencias:**
   ```powershell
   pip install -r requirements.txt
   ```
   
   Esto toma 2-3 minutos ☕

5. **Copia el archivo de configuración:**
   ```powershell
   copy env.example backend\.env
   ```

6. **Abre el archivo .env:**
   ```powershell
   notepad backend\.env
   ```

7. **Pega tu Gemini API Key:**
   
   Busca esta línea:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   
   Cámbiala por:
   ```
   GEMINI_API_KEY=AIzaSyD...xyz123
   ```
   
   (Pega TU key que copiaste en el Paso 1)

8. **Guarda y cierra** (Ctrl+S, Ctrl+W)

---

### PASO 3️⃣: Inicia el Servidor (1 min)

**Ejecuta este comando:**

```powershell
python start.py
```

**Deberías ver:**

```
🚀 Iniciando Sistema Multi-Agente Bolivia...

✅ Sistema listo!

🌐 Iniciando servidor FastAPI...
   URL: http://localhost:8000
   Docs: http://localhost:8000/docs

Para detener: Ctrl+C
```

---

## 🎉 ¡LISTO! Ahora Pruébalo

### Abre tu navegador:

```
http://localhost:8000/docs
```

Verás una interfaz interactiva con todos los endpoints.

---

## 💬 PRIMERA CONSULTA (30 segundos)

### En la página /docs:

1. **Busca el endpoint**: `POST /api/query`

2. **Click en** "Try it out"

3. **Pega este ejemplo:**
   ```json
   {
     "query": "¿Cuánto presupuesto necesito para abrir un restaurante?",
     "entrepreneur_id": "test_001"
   }
   ```

4. **Click en** "Execute"

5. **¡Mira la respuesta!** 🤖

Deberías ver algo como:

```json
{
  "status": "success",
  "query_intent": "FINANCIAL_ANALYSIS",
  "agent_insights": {
    "financial": {
      "response": "Para abrir un restaurante necesitas..."
    }
  },
  "recommendations": [
    "💰 Inversión recomendada: Bs. 27,000",
    "⚖️ Formalizar como S.R.L."
  ],
  "processing_time": 3.5
}
```

---

## ✅ Qué Puedes Hacer Ahora

### Prueba Diferentes Consultas:

**Financieras:**
```
"¿Cuánto cuesta un préstamo de 10,000 Bs?"
"Calcula mis impuestos si vendo 15,000 Bs al mes"
"¿Qué estructura legal me recomiendas?"
```

**De Mercado:**
```
"¿Cuál es el precio de la carne en La Paz?"
"¿Quiénes son mis competidores?"
"¿Cuándo hay más demanda de restaurantes?"
```

**Legales:**
```
"¿Cómo formalizo mi negocio?"
"¿Cuánto cuesta una S.R.L.?"
"¿Qué permisos necesito para comida?"
```

**De Ubicación:**
```
"¿Dónde abrir mi negocio en Santa Cruz?"
"¿Qué ferias hay en 2026?"
"¿Dónde consigo microcrédito?"
```

**Complejas:**
```
"Quiero abrir un restaurante con 20,000 Bs. Dame plan completo."
```

---

## 🔍 Ver los Logs

### En otra terminal:

```powershell
# Ver logs en tiempo real
Get-Content logs\app_*.log -Wait -Tail 50
```

Aquí verás todo lo que hace el sistema:
- Qué agentes se activan
- Qué herramientas usan
- Tiempos de respuesta
- Errores si los hay

---

## 📊 Endpoints Disponibles

| Endpoint | Descripción |
|----------|-------------|
| `GET /api/health` | Estado del sistema |
| `GET /api/agents/status` | Estado de los 5 agentes |
| `POST /api/query` | **Consulta principal** |
| `GET /api/history/{user_id}` | Historial de consultas |
| `POST /api/auth/register` | Registrar usuario |
| `POST /api/auth/login` | Login |
| `POST /api/whatsapp/webhook` | Webhook WhatsApp |
| `POST /api/upload/documents` | Subir documentos |

---

## 🎯 Los 5 Agentes

Tu sistema tiene 5 asesores expertos:

### 1. 💰 Financial Agent
- Presupuestos
- Microcréditos
- Impuestos
- Estructura legal

### 2. 📊 Market Agent
- Precios por ciudad
- Análisis de competencia
- Tendencias y demanda

### 3. ⚖️ Regulatory Agent
- Formalización (9 pasos)
- Permisos y licencias
- Calendario tributario

### 4. ✅ Tasks Agent
- Gestión de tareas
- Control de inventario
- Recordatorios

### 5. 📍 Location Agent
- Zonas comerciales
- Ferias y eventos
- Red de contactos

---

## 💡 Ejemplo Completo en Python

```python
import requests

# URL de tu API
API_URL = "http://localhost:8000"

# Tu primera consulta
response = requests.post(
    f"{API_URL}/api/query",
    json={
        "query": "Necesito ayuda para mi restaurante",
        "entrepreneur_id": "usuario_001"
    }
)

# Ver resultado
result = response.json()
print(f"Estado: {result['status']}")
print(f"Agentes usados: {list(result['agent_insights'].keys())}")
print(f"\nRecomendaciones:")
for rec in result['recommendations']:
    print(f"  - {rec}")
```

---

## 🔧 Comandos Útiles

### Ver estado del sistema:
```powershell
curl http://localhost:8000/api/health
```

### Detener el servidor:
```
Ctrl+C en la terminal donde corre
```

### Reiniciar el servidor:
```powershell
python start.py
```

### Verificar configuración:
```powershell
python verify_setup.py
```

---

## ⚠️ Troubleshooting

### "No se encuentra python"
```powershell
# Instala Python 3.10+ desde:
https://www.python.org/downloads/
```

### "pip no reconocido"
```powershell
python -m pip install -r requirements.txt
```

### "Error: GEMINI_API_KEY"
```powershell
# Abre y verifica:
notepad backend\.env

# Debe tener:
GEMINI_API_KEY=AIza...tu_key_real
```

### "Puerto 8000 ocupado"
```powershell
# Usa otro puerto:
cd backend
python -m uvicorn main:app --reload --port 8001
```

---

## 🎓 Documentación Completa

Si quieres profundizar:

| Documento | Para qué sirve |
|-----------|----------------|
| **INDEX.md** | Índice de toda la documentación |
| **EMPEZAR_AHORA.md** | Guía paso a paso |
| **EXAMPLES.md** | Ejemplos de consultas |
| **RESUMEN_PROYECTO.md** | Qué se construyó |
| **README.md** | Documentación técnica |

---

## ✨ ¡Estás Listo!

### Tu checklist:

- [x] Backend construido ✅
- [x] Gemini API configurado ✅
- [x] Servidor funcionando ✅
- [x] 5 Agentes activos ✅
- [x] 40+ Herramientas disponibles ✅

### Ahora:

**Abre:** http://localhost:8000/docs

**Y comienza a consultar! 🚀**

---

## 🎬 COMIENZA AHORA

```powershell
python start.py
```

**¡Eso es todo! Tu sistema multi-agente está listo para usar** 🎉

---

**Tiempo total de setup**: 5 minutos  
**Dificultad**: Fácil ⭐  
**Estado**: ✅ Listo  
**Siguiente paso**: ¡Pruébalo!


