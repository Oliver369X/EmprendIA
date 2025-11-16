#!/bin/bash

# ==========================================
# Script de Verificación - EmprendIA Mobile
# ==========================================

echo "🔍 Verificando configuración de EmprendIA Mobile..."
echo ""

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Contadores
SUCCESS=0
WARNINGS=0
ERRORS=0

# Función para verificar archivos
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✅${NC} $1 existe"
        ((SUCCESS++))
    else
        echo -e "${RED}❌${NC} $1 NO EXISTE"
        ((ERRORS++))
    fi
}

# Función para verificar directorios
check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✅${NC} $1/ existe"
        ((SUCCESS++))
    else
        echo -e "${RED}❌${NC} $1/ NO EXISTE"
        ((ERRORS++))
    fi
}

echo "📁 Verificando estructura de archivos..."
echo ""

# Archivos de configuración
check_file "package.json"
check_file "tsconfig.json"
check_file "app.config.ts"
check_file "eas.json"
check_file ".gitignore"

echo ""
echo "📂 Verificando directorios..."
echo ""

check_dir "src"
check_dir "src/types"
check_dir "src/services"
check_dir "src/config"
check_dir "src/screens"

echo ""
echo "📄 Verificando archivos de código..."
echo ""

check_file "src/types/index.ts"
check_file "src/services/api.ts"
check_file "src/config/env.ts"

echo ""
echo "📚 Verificando documentación..."
echo ""

check_file "README.md"
check_file "ENV_SETUP.md"
check_file "MIGRATION_SUMMARY.md"

echo ""
echo "🔧 Verificando Node.js y npm..."
echo ""

if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✅${NC} Node.js instalado: $NODE_VERSION"
    ((SUCCESS++))
    
    # Verificar versión mínima (18.x)
    NODE_MAJOR=$(echo $NODE_VERSION | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_MAJOR" -ge 18 ]; then
        echo -e "${GREEN}✅${NC} Versión de Node.js es suficiente (≥18)"
        ((SUCCESS++))
    else
        echo -e "${YELLOW}⚠️${NC} Node.js versión baja (actual: $NODE_MAJOR, recomendado: ≥18)"
        ((WARNINGS++))
    fi
else
    echo -e "${RED}❌${NC} Node.js NO instalado"
    ((ERRORS++))
fi

if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    echo -e "${GREEN}✅${NC} npm instalado: v$NPM_VERSION"
    ((SUCCESS++))
else
    echo -e "${RED}❌${NC} npm NO instalado"
    ((ERRORS++))
fi

echo ""
echo "📦 Verificando dependencias instaladas..."
echo ""

if [ -d "node_modules" ]; then
    echo -e "${GREEN}✅${NC} node_modules existe"
    ((SUCCESS++))
    
    # Verificar algunas dependencias clave
    if [ -d "node_modules/typescript" ]; then
        echo -e "${GREEN}✅${NC} TypeScript instalado"
        ((SUCCESS++))
    else
        echo -e "${YELLOW}⚠️${NC} TypeScript NO instalado. Ejecuta: npm install"
        ((WARNINGS++))
    fi
    
    if [ -d "node_modules/expo" ]; then
        echo -e "${GREEN}✅${NC} Expo instalado"
        ((SUCCESS++))
    else
        echo -e "${RED}❌${NC} Expo NO instalado. Ejecuta: npm install"
        ((ERRORS++))
    fi
    
    if [ -d "node_modules/expo-constants" ]; then
        echo -e "${GREEN}✅${NC} expo-constants instalado"
        ((SUCCESS++))
    else
        echo -e "${YELLOW}⚠️${NC} expo-constants NO instalado. Ejecuta: npm install"
        ((WARNINGS++))
    fi
else
    echo -e "${RED}❌${NC} node_modules NO existe. Ejecuta: npm install"
    ((ERRORS++))
fi

echo ""
echo "🎯 Verificando configuración de TypeScript..."
echo ""

if [ -f "tsconfig.json" ]; then
    if grep -q "\"strict\": true" tsconfig.json; then
        echo -e "${GREEN}✅${NC} Modo strict habilitado"
        ((SUCCESS++))
    else
        echo -e "${YELLOW}⚠️${NC} Modo strict NO habilitado (recomendado)"
        ((WARNINGS++))
    fi
    
    if grep -q "\"paths\"" tsconfig.json; then
        echo -e "${GREEN}✅${NC} Path aliases configurados"
        ((SUCCESS++))
    else
        echo -e "${YELLOW}⚠️${NC} Path aliases NO configurados"
        ((WARNINGS++))
    fi
fi

echo ""
echo "🔗 Verificando configuración de API..."
echo ""

if [ -f "app.config.ts" ]; then
    if grep -q "apiBaseUrl" app.config.ts; then
        echo -e "${GREEN}✅${NC} apiBaseUrl configurado en app.config.ts"
        ((SUCCESS++))
        
        # Mostrar URL configurada
        API_URL=$(grep "apiBaseUrl" app.config.ts | head -1)
        echo -e "   ${YELLOW}ℹ️${NC} $API_URL"
    else
        echo -e "${RED}❌${NC} apiBaseUrl NO configurado en app.config.ts"
        ((ERRORS++))
    fi
fi

echo ""
echo "=========================================="
echo "📊 RESUMEN"
echo "=========================================="
echo -e "${GREEN}✅ Éxitos:${NC} $SUCCESS"
echo -e "${YELLOW}⚠️  Advertencias:${NC} $WARNINGS"
echo -e "${RED}❌ Errores:${NC} $ERRORS"
echo "=========================================="
echo ""

if [ $ERRORS -eq 0 ]; then
    if [ $WARNINGS -eq 0 ]; then
        echo -e "${GREEN}🎉 ¡TODO PERFECTO!${NC} Tu configuración está lista."
        echo ""
        echo "Próximos pasos:"
        echo "1. npm install        (si aún no lo hiciste)"
        echo "2. npm start          (iniciar desarrollo)"
        echo "3. npm run type-check (verificar TypeScript)"
        exit 0
    else
        echo -e "${YELLOW}⚠️  HAY ADVERTENCIAS${NC} pero puedes continuar."
        echo ""
        echo "Considera revisar los puntos marcados con ⚠️"
        exit 0
    fi
else
    echo -e "${RED}❌ HAY ERRORES CRÍTICOS${NC}"
    echo ""
    echo "Soluciones comunes:"
    echo "• Ejecuta: npm install"
    echo "• Verifica que todos los archivos existan"
    echo "• Revisa MIGRATION_SUMMARY.md para más detalles"
    exit 1
fi


