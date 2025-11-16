# 🌐 Bolivia Emprendedores - Web App

## Frontend Web con Next.js y Material-UI

---

## 🚀 Inicio Rápido

### Prerrequisitos

```bash
# Node.js 18+ instalado
node --version
npm --version
```

### Instalación

```bash
cd web
npm install
```

### Ejecutar en Desarrollo

```bash
npm run dev
```

Abrir: http://localhost:3000

### Compilar para Producción

```bash
npm run build
npm start
```

---

## 📁 Estructura

```
web/
├── src/
│   ├── pages/              # Páginas Next.js
│   │   ├── index.js       # Home
│   │   ├── chat.js        # Chat con agentes
│   │   ├── profile.js     # Perfil y KPIs
│   │   ├── communities.js # Comunidades
│   │   └── _app.js        # Configuración global
│   └── lib/
│       └── api.js         # Cliente API
├── package.json
├── next.config.js
└── .env.local            # Variables de entorno
```

---

## 🎨 Características

- ✅ Next.js 14 (React Framework)
- ✅ Material-UI (Componentes modernos)
- ✅ Responsive design (móvil, tablet, desktop)
- ✅ Chat en tiempo real
- ✅ Audio input/output
- ✅ Perfil con KPIs
- ✅ Comunidades
- ✅ Dark mode ready

---

## 📱 Páginas

### 1. Home (`/`)
- Acciones rápidas por agente
- Botón principal de chat
- Navegación

### 2. Chat (`/chat`)
- Conversación con agentes
- Enviar texto
- Grabar audio (mic)
- Reproducir respuestas
- Ver agentes usados

### 3. Profile (`/profile`)
- Datos del emprendedor
- Estadísticas (consultas, conversaciones)
- KPIs y score general
- Emprendimientos

### 4. Communities (`/communities`)
- Lista de comunidades
- Unirse a comunidades
- Ver posts (próximamente)

---

## 🔗 Conexión con Backend

### Configurar URL

**Archivo:** `.env.local`

```env
# Desarrollo local
API_BASE_URL=http://localhost:8000/api

# Producción
API_BASE_URL=https://tu-api.com/api
```

---

## 🎨 Personalización

### Cambiar colores

**Archivo:** `src/pages/_app.js`

```javascript
const theme = createTheme({
  palette: {
    primary: {
      main: '#4A90E2',  // Azul principal
    },
    secondary: {
      main: '#50C878',  // Verde
    },
  },
});
```

---

## 📦 Dependencias

```json
{
  "next": "^14.0.4",
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "@mui/material": "^5.15.0",
  "@mui/icons-material": "^5.15.0",
  "axios": "^1.6.2",
  "swr": "^2.2.4"
}
```

---

## 🚀 Despliegue

### Vercel (Recomendado)

```bash
# Instalar Vercel CLI
npm install -g vercel

# Deploy
cd web
vercel
```

### Otros (Netlify, AWS, etc.)

```bash
npm run build
# Subir carpeta .next y out/
```

---

## 🔧 Variables de Entorno

```env
# .env.local
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
```

**Nota:** Usar `NEXT_PUBLIC_` para variables accesibles en el cliente.

---

## 🎯 Próximos Pasos

1. Instalar dependencias: `npm install`
2. Configurar API URL en `.env.local`
3. Ejecutar: `npm run dev`
4. Abrir: http://localhost:3000

---

**¡Frontend web listo!** 🌐



