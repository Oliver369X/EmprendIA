# 📱 EmprendIA - App Móvil React Native + TypeScript

App móvil para el Sistema Multi-Agente de emprendedores bolivianos.

---

## 🚀 Inicio Rápido

### Prerrequisitos

- Node.js 18+
- Expo CLI: `npm install -g expo-cli`
- Android Studio (para Android)
- Xcode (para iOS, solo Mac)

### Instalación

```bash
cd mobile
npm install
```

### Ejecutar en Desarrollo

```bash
# Iniciar Metro bundler
npm start

# Android (emulador o dispositivo)
npm run android

# iOS (solo Mac)
npm run ios

# Web (para testing rápido)
npm run web
```

---

## 📁 Estructura del Proyecto

```
mobile/
├── App.tsx                  # Entry point (migrado a TS)
├── app.config.ts            # Configuración Expo con env vars
├── tsconfig.json            # Configuración TypeScript
├── eas.json                 # Configuración EAS Build
├── src/
│   ├── config/
│   │   └── env.ts          # Variables de entorno
│   ├── types/
│   │   └── index.ts        # Tipos TypeScript
│   ├── services/
│   │   └── api.ts          # Cliente API con tipos
│   ├── screens/            # Pantallas (migrar a .tsx)
│   │   ├── HomeScreen.tsx
│   │   ├── ChatScreen.tsx
│   │   ├── ProfileScreen.tsx
│   │   ├── CommunitiesScreen.tsx
│   │   └── HistoryScreen.tsx
│   └── components/         # Componentes reutilizables
└── package.json
```

---

## ⚙️ Configuración de Variables de Entorno

### Desarrollo Local

Edita `app.config.ts`:

```typescript
extra: {
  apiBaseUrl: 'http://localhost:8000/api', // Cambia según tu setup
  enableAudio: true,
  enableCommunities: true,
}
```

**Nota para Android Emulator**: Usa `http://10.0.2.2:8000/api` en vez de `localhost`

### Producción

```typescript
extra: {
  apiBaseUrl: 'https://tu-backend.onrender.com/api',
  enableAnalytics: true,
}
```

Ver [ENV_SETUP.md](./ENV_SETUP.md) para más detalles.

---

## 🎯 Características

- ✅ **TypeScript** - Tipado fuerte en toda la app
- ✅ **Multi-Agente** - Chat con agentes especializados
- ✅ **Audio** - Input/output por voz (ElevenLabs)
- ✅ **Finanzas** - Dashboard financiero personal
- ✅ **Comunidad** - Grupos y cohortes de emprendedores
- ✅ **Offline** - Funcionalidad básica sin internet
- ✅ **Accesibilidad** - Modo alto contraste, tamaños de fuente

---

## 🔗 API Backend

### Configuración

El cliente API está en `src/services/api.ts` con:

- ✅ Tipos completos de TypeScript
- ✅ Interceptores para autenticación
- ✅ Manejo de errores centralizado
- ✅ Context API para estado global

### Uso Básico

```typescript
import { authAPI, queryAPI } from '@services/api';

// Login
const response = await authAPI.login({
  phone: '59170000000',
  password: 'password123',
});

// Enviar query a agente
const result = await queryAPI.sendQuery({
  query: '¿Cómo calculo mi precio?',
  entrepreneur_id: user.id,
});
```

### Endpoints Disponibles

| Módulo | Descripción | Métodos |
|--------|-------------|---------|
| `authAPI` | Autenticación | login, register, logout, getMe |
| `profileAPI` | Perfil de emprendedor | getProfile, updateProfile, getEnterprises |
| `conversationAPI` | Conversaciones | create, getMessages, sendMessage |
| `queryAPI` | Queries a agentes | sendQuery, getHistory |
| `communityAPI` | Comunidades | getCommunities, joinCommunity |
| `financialAPI` | Finanzas | createTransaction, getSummary |
| `audioAPI` | Audio | textToSpeech, speechToText |

Ver [src/services/api.ts](./src/services/api.ts) para documentación completa.

---

## 📱 Pantallas

| Pantalla | Descripción | Estado |
|----------|-------------|--------|
| **Home** | Dashboard principal | ✅ Base |
| **Chat** | Conversación con agentes | ✅ Base |
| **Communities** | Comunidades de emprendedores | ✅ Base |
| **History** | Historial de consultas | ✅ Base |
| **Profile** | Perfil y emprendimientos | ✅ Base |
| **Onboarding** | Tutorial primera vez | 🚧 Pendiente |
| **Finances** | Dashboard financiero | 🚧 Pendiente |

---

## 🎨 Diseño

### Colores

```typescript
const colors = {
  primary: '#4A90E2',    // Azul principal
  success: '#50C878',    // Verde
  error: '#FF6B6B',      // Rojo
  warning: '#FFA500',    // Naranja
  background: '#F5F5F5', // Gris claro
  text: '#333333',       // Gris oscuro
};
```

### Componentes UI

- **React Native Paper** - Material Design
- **React Navigation** - Navegación entre pantallas
- **Vector Icons** - Iconografía

---

## 🧪 Testing

```bash
# Type checking
npm run type-check

# Linting
npm run lint
```

---

## 📦 Build para Producción

### Con Expo EAS (Recomendado)

```bash
# Setup inicial
npm install -g eas-cli
eas login
eas build:configure

# Build Android
eas build --platform android --profile production

# Build iOS
eas build --platform ios --profile production
```

### Build Local

```bash
# Android
npm run android -- --variant=release

# iOS (solo Mac)
npm run ios -- --configuration Release
```

---

## 🚀 Deploy

Ver [../DEPLOY_GUIDE.md](../DEPLOY_GUIDE.md) para instrucciones completas de deploy.

Resumen rápido:

1. **Backend**: Deploy en Render/Digital Ocean
2. **Actualizar** `app.config.ts` con URL de producción
3. **Build** con EAS: `eas build --platform all`
4. **Publicar** en Play Store / App Store

---

## 📚 Documentación Adicional

- [ENV_SETUP.md](./ENV_SETUP.md) - Configuración de variables de entorno
- [../DEPLOY_GUIDE.md](../DEPLOY_GUIDE.md) - Guía completa de deploy
- [../docs app.txt](../docs%20app.txt) - Especificaciones funcionales completas

---

## 🛠️ Stack Tecnológico

- **Framework**: React Native + Expo
- **Lenguaje**: TypeScript
- **State Management**: Context API + AsyncStorage
- **Networking**: Axios
- **UI Library**: React Native Paper
- **Navigation**: React Navigation v6
- **Audio**: Expo AV

---

## 🤝 Contribuir

1. Fork el proyecto
2. Crea tu feature branch: `git checkout -b feature/nueva-funcionalidad`
3. Commit tus cambios: `git commit -m 'Agrega nueva funcionalidad'`
4. Push a la branch: `git push origin feature/nueva-funcionalidad`
5. Abre un Pull Request

---

## 📄 Licencia

Este proyecto es parte de EmprendIA - Sistema de mentorship con IA para emprendedores bolivianos.

---

**¡Listo para desarrollar!** 🚀


