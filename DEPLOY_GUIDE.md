# 🚀 Guía Completa de Deploy - EmprendIA

Esta guía cubre el deploy completo del sistema: Backend (FastAPI) y App Móvil (React Native).

---

## 📋 Tabla de Contenidos

1. [Prerequisitos](#prerequisitos)
2. [Deploy del Backend](#deploy-del-backend)
   - [Opción A: Render.com (Recomendado)](#opción-a-rendercom-recomendado)
   - [Opción B: Digital Ocean](#opción-b-digital-ocean)
   - [Opción C: Railway](#opción-c-railway)
3. [Deploy de la App Móvil](#deploy-de-la-app-móvil)
4. [Configuración de Variables de Entorno](#configuración-de-variables-de-entorno)
5. [Testing y Troubleshooting](#testing-y-troubleshooting)

---

## Prerequisitos

### Para el Backend

- [ ] Cuenta en Render.com o Digital Ocean
- [ ] Base de datos PostgreSQL (Render la incluye)
- [ ] API Keys:
  - Claude API Key (Anthropic)
  - ElevenLabs API Key (opcional, para audio)
- [ ] Repositorio en GitHub

### Para la App Móvil

- [ ] Node.js 18+ instalado
- [ ] Expo CLI: `npm install -g expo-cli`
- [ ] Cuenta en Expo (para EAS Build)
- [ ] Android Studio (para Android)
- [ ] Xcode (para iOS, solo en Mac)

---

## Deploy del Backend

### Opción A: Render.com (Recomendado)

**✅ Ventajas**: Gratis, fácil, deploy automático, incluye PostgreSQL.

#### Paso 1: Preparar el Repositorio

```bash
# Asegúrate de tener estos archivos en tu repo
git add render.yaml Dockerfile requirements.txt
git commit -m "Add deploy config"
git push origin main
```

#### Paso 2: Crear Cuenta en Render

1. Ve a [render.com](https://render.com)
2. Regístrate con GitHub
3. Autoriza acceso a tu repositorio

#### Paso 3: Deploy Automático

1. **Dashboard de Render** → **New** → **Blueprint**
2. Conecta tu repositorio
3. Render detectará automáticamente `render.yaml`
4. Click en **Apply**

#### Paso 4: Configurar Variables de Entorno

En el dashboard de tu servicio:

```
CLAUDE_API_KEY=sk-ant-api03-...
ELEVENLABS_API_KEY=...
SECRET_KEY=(generado automáticamente)
DATABASE_URL=(generado automáticamente)
```

#### Paso 5: ¡Listo!

Tu backend estará disponible en:
```
https://tu-servicio.onrender.com
```

**Probar**: Abre `https://tu-servicio.onrender.com/docs`

---

### Opción B: Digital Ocean

**✅ Ventajas**: Más control, mejor performance, IP fija.

#### Paso 1: Crear Droplet

1. Panel de Digital Ocean → **Create** → **Droplet**
2. Selecciona:
   - **Ubuntu 22.04 LTS**
   - **Basic Plan** ($6/mes mínimo)
   - **1GB RAM / 1 CPU** (o superior)
   - Región más cercana (ej: NYC, SFO)

3. Agrega tu SSH key o usa password

#### Paso 2: Conectar al Servidor

```bash
ssh root@tu-ip-del-droplet
```

#### Paso 3: Instalar Docker

```bash
# Actualizar sistema
apt update && apt upgrade -y

# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Instalar Docker Compose
apt install docker-compose -y

# Verificar instalación
docker --version
docker-compose --version
```

#### Paso 4: Clonar Repositorio

```bash
# Instalar Git
apt install git -y

# Clonar tu repo
git clone https://github.com/tu-usuario/tu-repo.git
cd tu-repo
```

#### Paso 5: Configurar Variables de Entorno

```bash
# Crear archivo .env
nano .env
```

Pega esto (cambia los valores):

```env
DATABASE_URL=postgresql://postgres:tu-password@db:5432/emprend_ia
POSTGRES_DB=emprend_ia
POSTGRES_USER=postgres
POSTGRES_PASSWORD=tu-password-seguro
CLAUDE_API_KEY=sk-ant-api03-...
ELEVENLABS_API_KEY=...
SECRET_KEY=genera-un-secreto-seguro
ENVIRONMENT=production
```

Guardar: `Ctrl + O`, `Enter`, `Ctrl + X`

#### Paso 6: Ejecutar con Docker

```bash
# Levantar todos los servicios
docker-compose up -d

# Ver logs
docker-compose logs -f backend

# Verificar que está corriendo
docker-compose ps
```

#### Paso 7: Configurar Firewall

```bash
# Permitir HTTP/HTTPS
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 22/tcp
ufw enable
```

#### Paso 8: Acceder

Tu backend estará en: `http://tu-ip-droplet/api/docs`

**Opcional**: Configurar dominio y SSL:

```bash
# Instalar Certbot
apt install certbot python3-certbot-nginx -y

# Obtener certificado SSL (si tienes dominio)
certbot --nginx -d tu-dominio.com
```

---

### Opción C: Railway

**✅ Ventajas**: Muy simple, $5/mes de créditos gratis.

1. [railway.app](https://railway.app) → **New Project**
2. **Deploy from GitHub**
3. Selecciona tu repo
4. Railway detecta Python automáticamente
5. Agrega **PostgreSQL** desde el dashboard
6. Configura variables de entorno
7. ¡Deploy automático!

---

## Deploy de la App Móvil

### Paso 1: Actualizar URL del Backend

Edita `mobile/app.config.ts`:

```typescript
extra: {
  apiBaseUrl: 'https://tu-backend.onrender.com/api', // ← Cambia esto
  // ...
}
```

### Paso 2: Instalar Dependencias

```bash
cd mobile
npm install
```

### Paso 3: Testing Local

```bash
# Probar en tu teléfono con Expo Go
npm start

# Escanea el QR con Expo Go (iOS/Android)
```

### Paso 4: Build para Producción

#### Opción A: Expo EAS Build (Recomendado)

```bash
# Instalar EAS CLI
npm install -g eas-cli

# Login en Expo
eas login

# Configurar proyecto
eas build:configure

# Build para Android
eas build --platform android --profile production

# Build para iOS (requiere Mac y Apple Developer Account)
eas build --platform ios --profile production
```

El build tomará 10-20 minutos. Recibirás un link para descargar el APK/IPA.

#### Opción B: Build Local

**Android**:

```bash
npm run android

# El APK estará en:
# android/app/build/outputs/apk/release/app-release.apk
```

**iOS** (solo Mac):

```bash
npm run ios

# Luego usar Xcode para archivar y subir a App Store
```

### Paso 5: Publicar en Tiendas

#### Google Play Store

1. Crea cuenta en [Google Play Console](https://play.google.com/console) ($25 único)
2. **Create App** → Completa información
3. Sube el APK/AAB
4. Completa políticas de privacidad
5. **Submit for Review**

#### Apple App Store

1. Crea cuenta en [Apple Developer](https://developer.apple.com) ($99/año)
2. **App Store Connect** → **My Apps** → **+**
3. Sube el IPA desde Xcode
4. Completa información
5. **Submit for Review**

---

## Configuración de Variables de Entorno

### Backend

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `DATABASE_URL` | URL de PostgreSQL | `postgresql://user:pass@host:5432/db` |
| `CLAUDE_API_KEY` | API key de Anthropic | `sk-ant-api03-...` |
| `ELEVENLABS_API_KEY` | API key de ElevenLabs | `el_...` |
| `SECRET_KEY` | Secret para JWT | `tu-secret-muy-seguro` |
| `ENVIRONMENT` | Entorno | `production` |

### App Móvil

En `app.config.ts`:

```typescript
extra: {
  apiBaseUrl: 'https://tu-backend.onrender.com/api',
  enableAudio: true,
  enableCommunities: true,
  enableAnalytics: true,
}
```

---

## Testing y Troubleshooting

### Verificar Backend

```bash
# Test de health check
curl https://tu-backend.onrender.com/health

# Debería responder:
# {"status": "healthy"}

# Ver logs en Render
# Dashboard → Tu servicio → Logs
```

### Verificar App Móvil

```typescript
// En cualquier componente
import { authAPI } from '@services/api';

const testBackend = async () => {
  try {
    // Intenta registrar un usuario de prueba
    const response = await authAPI.register({
      phone: '59170000000',
      password: 'test123',
      full_name: 'Test User',
    });
    console.log('✅ Backend conectado:', response);
  } catch (error) {
    console.error('❌ Error:', error);
  }
};
```

### Problemas Comunes

#### ❌ Error: Network request failed

**Causa**: URL incorrecta o backend no responde.

**Solución**:
1. Verifica que el backend esté corriendo
2. Revisa la URL en `app.config.ts`
3. Verifica CORS en el backend

#### ❌ Error: 500 Internal Server Error

**Causa**: Error en el backend.

**Solución**:
1. Revisa los logs: `docker-compose logs backend`
2. Verifica variables de entorno
3. Verifica conexión a base de datos

#### ❌ Build failed en Expo

**Causa**: Dependencias incompatibles.

**Solución**:
```bash
# Limpiar cache
rm -rf node_modules
npm install

# Actualizar Expo
npx expo-cli upgrade
```

---

## 🎉 ¡Deploy Completado!

Tu sistema está ahora en producción:

- **Backend**: `https://tu-backend.onrender.com`
- **API Docs**: `https://tu-backend.onrender.com/docs`
- **App Móvil**: Descargable desde Expo o tiendas

### Próximos Pasos

1. [ ] Configurar monitoreo (Sentry, LogRocket)
2. [ ] Configurar analytics (Mixpanel, Google Analytics)
3. [ ] Configurar backups automáticos de DB
4. [ ] Agregar dominio personalizado
5. [ ] Configurar SSL/HTTPS
6. [ ] Implementar CI/CD con GitHub Actions

---

**¿Problemas?** Revisa los logs o contacta al equipo de desarrollo.


