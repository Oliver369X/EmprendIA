# 🌐 FRONTEND WEB - React/Next.js

## App Web Completa con Next.js + Material-UI

---

## ✅ LO QUE SE CREÓ

### Estructura Completa

```
web/
├── package.json           # Dependencias Next.js
├── next.config.js         # Configuración Next.js
├── .env.local            # Variables de entorno
├── src/
│   ├── pages/            # Páginas de la app
│   │   ├── _app.js      # Configuración global (Material-UI)
│   │   ├── index.js     # Home - Acciones rápidas
│   │   ├── chat.js      # Chat con agentes
│   │   ├── profile.js   # Perfil y KPIs
│   │   └── communities.js # Comunidades
│   └── lib/
│       └── api.js       # Cliente API completo
└── README.md
```

---

## 🎨 PÁGINAS IMPLEMENTADAS

### 1. Home (`/`)

**Características:**
- Bienvenida al usuario
- 4 tarjetas de acciones rápidas (por agente)
- Botón principal para chat
- Navegación superior

**Acciones rápidas:**
- 💼 Asesoría Financiera → `/chat?agent=financial`
- 📈 Análisis de Mercado → `/chat?agent=market`
- ⚖️ Asesoría Legal → `/chat?agent=regulatory`
- 📍 Ubicación → `/chat?agent=location`

---

### 2. Chat (`/chat`)

**Características:**
- Chat en tiempo real con agentes
- Input de texto con multiline
- Botón de enviar
- Botón de audio (mic)
- Muestra agentes usados en cada respuesta
- Botón de reproducir audio por respuesta
- Scroll automático

**Funcionalidades:**
- Crear conversación automáticamente
- Enviar mensajes de texto
- Ver respuestas de agentes
- Reproducir respuestas en audio (TTS)
- Grabar audio (preparado para STT)

---

### 3. Profile (`/profile`)

**Características:**
- Avatar del usuario
- Nombre y ciudad
- 3 cards con estadísticas:
  - Consultas realizadas
  - Conversaciones
  - Comunidades
- Score general (0-100) con barra de progreso
- Lista de emprendimientos
- KPIs detallados

---

### 4. Communities (`/communities`)

**Características:**
- Grid de comunidades disponibles
- Información de cada comunidad:
  - Nombre y descripción
  - Número de miembros
  - Tags/categorías
- Botón "Unirse"
- Botón "Crear" comunidad

---

## 🔗 INTEGRACIÓN CON BACKEND

### Cliente API Completo

**Archivo:** `src/lib/api.js`

**Incluye:**
- `authAPI` - Login, registro
- `queryAPI` - Consultas
- `conversationAPI` - Conversaciones y mensajes
- `profileAPI` - Perfil y KPIs
- `communityAPI` - Comunidades
- `audioAPI` - Audio TTS/STT

**Ejemplo de uso:**

```javascript
import { conversationAPI } from '../lib/api';

// Crear conversación
const conv = await conversationAPI.createConversation('user_001', 'Mi conversación');

// Enviar mensaje
const response = await conversationAPI.sendMessage(conv.id, '¿Cuánto necesito?');

// Usar respuesta
console.log(response.response);
console.log(response.agents_used);
```

---

## 🎨 DISEÑO

### Material-UI Theme

```javascript
{
  primary: '#4A90E2',    // Azul
  secondary: '#50C878',  // Verde
  error: '#FF6B6B',      // Rojo
  warning: '#FFA500',    // Naranja
}
```

### Componentes Usados

- `AppBar` - Barra superior
- `Container` - Layout responsive
- `Card` - Tarjetas de información
- `TextField` - Inputs
- `Button` - Botones
- `IconButton` - Botones con iconos
- `Chip` - Tags/labels
- `Avatar` - Avatares
- `LinearProgress` - Barras de progreso

---

## 📱 RESPONSIVE

- **Mobile:** < 600px - 1 columna
- **Tablet:** 600-960px - 2 columnas
- **Desktop:** > 960px - 3-4 columnas

**Funciona perfectamente en:**
- 📱 Móvil
- 📲 Tablet
- 💻 Desktop
- 🖥️ Pantallas grandes

---

## 🚀 INSTALACIÓN Y USO

### Paso 1: Instalar dependencias

```bash
cd web
npm install
```

### Paso 2: Configurar API URL

**Crear:** `web/.env.local`

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
```

### Paso 3: Ejecutar

```bash
npm run dev
```

### Paso 4: Abrir

```
http://localhost:3000
```

---

## 🎯 FUNCIONALIDADES

### Audio

**Text-to-Speech:**
```javascript
import { audioAPI } from '../lib/api';

// Reproducir texto
const audioBlob = await audioAPI.textToSpeech('Hola mundo');
const audioUrl = URL.createObjectURL(audioBlob);
const audio = new Audio(audioUrl);
audio.play();
```

**Speech-to-Text:**
```javascript
// Grabar audio del micrófono
const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
const mediaRecorder = new MediaRecorder(stream);
// ... grabar ...

// Transcribir
const transcription = await audioAPI.speechToText(audioBlob, 'user_001');
console.log(transcription.transcription);
```

---

## 📊 COMPARACIÓN: Web vs Mobile

| Característica | Web (Next.js) | Mobile (React Native) |
|----------------|---------------|------------------------|
| Framework | Next.js | Expo |
| UI Library | Material-UI | React Native Paper |
| Navegación | Next.js Router | React Navigation |
| Audio | Web Audio API | Expo AV |
| Storage | localStorage | AsyncStorage |
| Deploy | Vercel/Netlify | Play Store/App Store |

**Ambos comparten:**
- Mismo backend (50 endpoints)
- Mismo cliente API
- Mismas funcionalidades
- Mismo diseño (adaptado)

---

## 🌟 VENTAJAS DE LA WEB APP

1. **Sin instalación** - Usar desde el navegador
2. **Multiplataforma** - Windows, Mac, Linux, móvil
3. **Actualizaciones instantáneas** - Sin descargar
4. **SEO** - Indexable en Google
5. **PWA** - Puede instalarse como app
6. **Desktop friendly** - Pantalla grande

---

## 🔧 PRÓXIMAS MEJORAS

### Fáciles de agregar:

- [ ] Modo oscuro (Dark mode)
- [ ] PWA (Progressive Web App)
- [ ] Notificaciones web
- [ ] Búsqueda en historial
- [ ] Exportar conversaciones PDF
- [ ] Compartir respuestas
- [ ] Gráficos de KPIs
- [ ] Timeline de actividad

---

## 📦 DESPLIEGUE

### Vercel (Gratis)

```bash
npm install -g vercel
cd web
vercel
```

**Resultado:** URL pública en minutos.

### Netlify (Gratis)

```bash
npm install -g netlify-cli
cd web
npm run build
netlify deploy
```

### Docker

**Crear** `web/Dockerfile`:

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

```bash
docker build -t bolivia-web .
docker run -p 3000:3000 bolivia-web
```

---

## ✅ RESUMEN

| Componente | Estado |
|------------|--------|
| Home Page | ✅ Creado |
| Chat Page | ✅ Creado |
| Profile Page | ✅ Creado |
| Communities Page | ✅ Creado |
| Cliente API | ✅ Completo |
| Material-UI | ✅ Configurado |
| Responsive | ✅ Sí |
| Audio TTS | ✅ Implementado |
| Audio STT | ✅ Preparado |

---

## 🎉 RESULTADO

**Ahora tienes 2 frontends:**

1. **Mobile** (React Native/Expo) - Para iOS/Android
2. **Web** (Next.js/Material-UI) - Para navegador

**Ambos consumen el mismo backend FastAPI con 50 endpoints.**

---

**¡Frontend web listo para usar!** 🌐



