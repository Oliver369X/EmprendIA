#!/bin/bash

# Script de inicio rápido para Sistema Multi-Agente Bolivia

echo "🚀 Iniciando Sistema Multi-Agente Bolivia..."
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no encontrado. Por favor instalar Python 3.10+"
    exit 1
fi

# Verificar si existe .env
if [ ! -f "backend/.env" ]; then
    echo "⚠️  Archivo .env no encontrado"
    echo "📋 Copiando env.example a backend/.env..."
    cp env.example backend/.env
    echo ""
    echo "⚠️  IMPORTANTE: Edita backend/.env y configura:"
    echo "   - GEMINI_API_KEY (obligatorio)"
    echo "   - DATABASE_URL (si usas PostgreSQL)"
    echo "   - MONGODB_URL (si usas MongoDB)"
    echo "   - REDIS_URL (si usas Redis)"
    echo ""
    read -p "Presiona Enter cuando hayas configurado .env..."
fi

# Activar entorno virtual si existe
if [ -d "venv" ]; then
    echo "🔧 Activando entorno virtual..."
    source venv/bin/activate
else
    echo "⚠️  Entorno virtual no encontrado"
    echo "Creando entorno virtual..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ Entorno virtual creado"
fi

# Instalar dependencias
echo "📦 Verificando dependencias..."
pip install -q -r requirements.txt

# Crear directorios necesarios
echo "📁 Creando directorios..."
mkdir -p uploads logs data

# Verificar que existen datos semilla
if [ ! -f "data/bolivia_prices.json" ]; then
    echo "⚠️  Datos semilla no encontrados en data/"
fi

echo ""
echo "✅ Sistema listo!"
echo ""
echo "🌐 Iniciando servidor FastAPI..."
echo "   URL: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""
echo "Para detener: Ctrl+C"
echo ""

# Iniciar FastAPI
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000


