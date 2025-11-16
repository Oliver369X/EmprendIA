# 🔧 Configuración de Variables de Entorno

## Variables de Entorno para la App Móvil

La app móvil consume el backend mediante variables de entorno configuradas en `app.config.ts`.

### Configuración Local (Desarrollo)

1. **Edita `app.config.ts`** y cambia la URL según tu entorno:

```typescript
extra: {
  apiBaseUrl: process.env.API_BASE_URL || 'http://localhost:8000/api',
  // ...
}
```

2. **Para Android en emulador**, usa:
   - `http://10.0.2.2:8000/api` (emulador Android)

3. **Para iOS en simulador**, usa:
   - `http://localhost:8000/api` (simulador iOS)

4. **Para dispositivo físico**, usa:
   - `http://TU-IP-LOCAL:8000/api` (ejemplo: `http://192.168.1.100:8000/api`)

### Configuración de Producción

#### Opción 1: Variables de Entorno en Build

```bash
# Al hacer build con EAS
API_BASE_URL=https://tu-backend.onrender.com/api eas build --platform android
```

#### Opción 2: Editar app.config.ts

```typescript
extra: {
  apiBaseUrl: 'https://tu-backend.onrender.com/api',
  enableAnalytics: true,
}
```

## Deploy del Backend

### Digital Ocean

1. **Crea un Droplet** (Ubuntu 22.04, mínimo 1GB RAM)

2. **Conecta por SSH**:
```bash
ssh root@tu-ip-servidor
```

3. **Instala Docker**:
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

4. **Clona tu repositorio**:
```bash
git clone https://github.com/tu-usuario/tu-repo.git
cd tu-repo
```

5. **Configura variables de entorno**:
```bash
cp .env.example .env
nano .env
# Edita las variables
```

6. **Ejecuta con Docker**:
```bash
docker-compose up -d
```

### Render

1. **Crea cuenta en [Render.com](https://render.com)**

2. **Nuevo Web Service** → Conecta tu repo de GitHub

3. **Configura el servicio**:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

4. **Variables de entorno** (en Render Dashboard):
```
DATABASE_URL=postgresql://...
CLAUDE_API_KEY=sk-...
ELEVENLABS_API_KEY=...
```

5. **Deploy automático** en cada push a `main`

### Vercel/Railway (Alternativas)

Similar a Render, conecta GitHub y configura las variables de entorno.

## Actualizar la App después del Deploy

1. **Cambia `app.config.ts`**:
```typescript
apiBaseUrl: 'https://tu-backend.onrender.com/api'
```

2. **Rebuild la app**:
```bash
npm run android
# o
npm run ios
```

## Testing

Para probar la conexión:

```typescript
// En cualquier componente
import { authAPI } from '@services/api';

const testConnection = async () => {
  try {
    const response = await authAPI.getMe();
    console.log('Conexión exitosa:', response);
  } catch (error) {
    console.error('Error de conexión:', error);
  }
};
```

## Troubleshooting

### Error: Network request failed

- ✅ Verifica que el backend esté corriendo
- ✅ Verifica la URL en `app.config.ts`
- ✅ En Android emulador, usa `10.0.2.2` en vez de `localhost`
- ✅ Verifica CORS en el backend

### Error: 401 Unauthorized

- ✅ Token expirado, intenta logout/login
- ✅ Verifica headers en el backend

### Error: Timeout

- ✅ Aumenta timeout en `api.ts`: `timeout: 60000`
- ✅ Optimiza endpoints del backend


