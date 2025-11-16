# ⚡ Quick Start - EmprendIA

Guía rápida para poner en marcha todo el sistema.

---

## 📋 Checklist Inicial

Antes de empezar, asegúrate de tener:

- [ ] Node.js 18+ instalado
- [ ] Python 3.11+ instalado
- [ ] PostgreSQL instalado (o cuenta en Render)
- [ ] Git instalado
- [ ] Claude API Key de Anthropic
- [ ] (Opcional) ElevenLabs API Key

---

## 🚀 Setup Rápido (5 minutos)

### 1. Clonar Repositorio

```bash
git clone https://github.com/tu-usuario/emprend-ia.git
cd emprend-ia
```

### 2. Backend

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
nano .env  # Edita con tus API keys

# Ejecutar migraciones (si aplica)
# python -m alembic upgrade head

# Iniciar servidor
uvicorn main:app --reload
```

Backend corriendo en: `http://localhost:8000`
Docs: `http://localhost:8000/docs`

### 3. App Móvil

```bash
cd mobile

# Instalar dependencias
npm install

# Iniciar app
npm start
```

Escanea el QR con Expo Go en tu teléfono.

---

## 🔧 Configuración

### Backend - Variables de Entorno

Edita `.env`:

```env
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/emprend_ia

# API Keys
CLAUDE_API_KEY=sk-ant-api03-tu-key-aqui
ELEVENLABS_API_KEY=tu-key-aqui  # Opcional

# Security
SECRET_KEY=genera-un-secret-seguro-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Environment
ENVIRONMENT=development
```

### App Móvil - Variables de Entorno

Edita `mobile/app.config.ts`:

```typescript
extra: {
  apiBaseUrl: 'http://localhost:8000/api',
  // Para Android emulator: 'http://10.0.2.2:8000/api'
  enableAudio: true,
  enableCommunities: true,
}
```

---

## ✅ Verificar que Todo Funciona

### 1. Backend

```bash
# Test de health
curl http://localhost:8000/health

# Debería responder:
# {"status":"healthy"}
```

### 2. App Móvil

En la app:
1. Abre la pantalla de Chat
2. Envía un mensaje: "Hola"
3. Deberías recibir respuesta del agente

Si hay error "Network request failed":
- Verifica que el backend esté corriendo
- Verifica la URL en `app.config.ts`
- En Android emulator, usa `10.0.2.2` en vez de `localhost`

---

## 📱 Arquitectura Simplificada

```
┌─────────────────┐
│   App Móvil     │
│  (React Native) │
│   TypeScript    │
└────────┬────────┘
         │ HTTPS/REST
         ▼
┌─────────────────┐
│   Backend API   │
│    (FastAPI)    │
│     Python      │
└────────┬────────┘
         │
         ├──────► Claude API (Anthropic)
         ├──────► ElevenLabs API (Audio)
         └──────► PostgreSQL (Database)
```

---

## 🎯 Próximos Pasos

### Desarrollo

1. [ ] Implementar autenticación (registro/login)
2. [ ] Conectar agentes especializados
3. [ ] Agregar pantallas de finanzas
4. [ ] Implementar comunidades
5. [ ] Testing end-to-end

### Deploy

Ver [DEPLOY_GUIDE.md](./DEPLOY_GUIDE.md) para instrucciones completas.

Resumen:
1. Backend → Render.com (gratis)
2. Database → PostgreSQL en Render (gratis)
3. App → EAS Build + publicar en tiendas

---

## 📚 Documentación

| Archivo | Descripción |
|---------|-------------|
| [DEPLOY_GUIDE.md](./DEPLOY_GUIDE.md) | Guía completa de deploy |
| [mobile/README.md](./mobile/README.md) | Documentación de la app móvil |
| [mobile/ENV_SETUP.md](./mobile/ENV_SETUP.md) | Config de variables de entorno |
| [docs app.txt](./docs%20app.txt) | Especificaciones funcionales |

---

## 🐛 Troubleshooting

### Backend no inicia

```bash
# Verificar Python
python --version  # Debe ser 3.11+

# Reinstalar dependencias
pip install --upgrade -r requirements.txt

# Verificar .env
cat .env  # Revisa que tengas todas las variables
```

### App no conecta al backend

1. **Verifica que el backend esté corriendo**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **Android Emulator**:
   - Usa `http://10.0.2.2:8000/api` en vez de `localhost`

3. **iOS Simulator**:
   - `localhost` debería funcionar

4. **Dispositivo Físico**:
   - Usa tu IP local: `http://192.168.1.XXX:8000/api`
   - Backend y teléfono deben estar en la misma red WiFi

### TypeScript Errors

```bash
cd mobile
npm run type-check  # Ver errores específicos
```

---

## 💡 Tips de Desarrollo

### Recarga Rápida

- **Backend**: Uvicorn con `--reload` recarga automáticamente
- **App**: Shake device → Reload, o `r` en terminal de Metro

### Debugging

**Backend**:
```python
import pdb; pdb.set_trace()  # Breakpoint
```

**App**:
```typescript
console.log('Debug:', variable);
```

### Testing API

Usa FastAPI Docs (Swagger):
- `http://localhost:8000/docs`

O Postman/Insomnia con:
- Base URL: `http://localhost:8000`
- Headers: `Authorization: Bearer <token>`

---

## 🎉 ¡Todo Listo!

Tu ambiente de desarrollo está configurado.

**Comandos para recordar**:

```bash
# Backend
uvicorn main:app --reload

# App Móvil
cd mobile && npm start
```

**¿Problemas?**
- Revisa logs del backend
- Revisa Metro Bundler de React Native
- Consulta DEPLOY_GUIDE.md

---

**Happy Coding!** 🚀


