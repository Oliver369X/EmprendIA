# Script para subir proyecto a GitHub
# Ejecutar: .\subir_a_github.ps1

Write-Host "🚀 Preparando proyecto para GitHub..." -ForegroundColor Cyan
Write-Host ""

# Verificar que .gitignore existe
if (-not (Test-Path ".gitignore")) {
    Write-Host "❌ Error: .gitignore no encontrado" -ForegroundColor Red
    exit 1
}

Write-Host "✅ .gitignore encontrado" -ForegroundColor Green

# Verificar que no hay .env en staging
if (Test-Path "backend\.env") {
    Write-Host "⚠️  ADVERTENCIA: backend\.env existe" -ForegroundColor Yellow
    Write-Host "   Asegúrate de que esté en .gitignore" -ForegroundColor Yellow
    Write-Host ""
}

# Inicializar git si no existe
if (-not (Test-Path ".git")) {
    Write-Host "📦 Inicializando repositorio git..." -ForegroundColor Cyan
    git init
    Write-Host "✅ Repositorio inicializado" -ForegroundColor Green
} else {
    Write-Host "✅ Repositorio git ya existe" -ForegroundColor Green
}

Write-Host ""
Write-Host "📋 Archivos que se van a agregar:" -ForegroundColor Cyan
Write-Host ""

# Mostrar estado
git status --short

Write-Host ""
Write-Host "⚠️  VERIFICA QUE NO APAREZCAN:" -ForegroundColor Yellow
Write-Host "   - backend\.env" -ForegroundColor Yellow
Write-Host "   - venv/" -ForegroundColor Yellow
Write-Host "   - node_modules/" -ForegroundColor Yellow
Write-Host "   - logs/" -ForegroundColor Yellow
Write-Host ""

$confirm = Read-Host "¿Continuar? (S/N)"

if ($confirm -ne "S" -and $confirm -ne "s") {
    Write-Host "❌ Cancelado" -ForegroundColor Red
    exit 0
}

# Agregar archivos
Write-Host ""
Write-Host "📤 Agregando archivos..." -ForegroundColor Cyan
git add .

# Verificar que .env no se agregó
$envInStaging = git ls-files | Select-String "\.env$"
if ($envInStaging) {
    Write-Host ""
    Write-Host "❌ ERROR: Archivos .env detectados en staging!" -ForegroundColor Red
    Write-Host "   Archivos:" -ForegroundColor Red
    $envInStaging | ForEach-Object { Write-Host "   - $_" -ForegroundColor Red }
    Write-Host ""
    Write-Host "   Ejecuta: git reset" -ForegroundColor Yellow
    Write-Host "   Y verifica tu .gitignore" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Archivos agregados (sin .env)" -ForegroundColor Green

# Commit
Write-Host ""
$commitMessage = Read-Host "Mensaje del commit (Enter para usar default)"

if ([string]::IsNullOrWhiteSpace($commitMessage)) {
    $commitMessage = "Initial commit: Sistema multi-agente completo

- Backend FastAPI con 50 endpoints
- 5 agentes especializados
- Frontend web (Next.js)
- Frontend mobile (React Native)
- Docker Compose para bases de datos
- Sistema de audio (TTS/STT)
- Procesamiento de documentos
- KPIs y métricas"
}

Write-Host ""
Write-Host "💾 Creando commit..." -ForegroundColor Cyan
git commit -m $commitMessage

Write-Host ""
Write-Host "✅ Commit creado" -ForegroundColor Green
Write-Host ""

# Preguntar si quiere agregar remote
$addRemote = Read-Host "¿Agregar remote de GitHub? (S/N)"

if ($addRemote -eq "S" -or $addRemote -eq "s") {
    $repoUrl = Read-Host "URL del repositorio (ej: https://github.com/usuario/repo.git)"
    
    if (-not [string]::IsNullOrWhiteSpace($repoUrl)) {
        Write-Host ""
        Write-Host "🔗 Agregando remote..." -ForegroundColor Cyan
        git remote add origin $repoUrl
        Write-Host "✅ Remote agregado" -ForegroundColor Green
        
        Write-Host ""
        $push = Read-Host "¿Subir a GitHub ahora? (S/N)"
        
        if ($push -eq "S" -or $push -eq "s") {
            Write-Host ""
            Write-Host "📤 Subiendo a GitHub..." -ForegroundColor Cyan
            git branch -M main
            git push -u origin main
            Write-Host ""
            Write-Host "✅ ¡Proyecto subido a GitHub!" -ForegroundColor Green
        }
    }
}

Write-Host ""
Write-Host "✅ Proceso completado" -ForegroundColor Green
Write-Host ""
Write-Host "📝 Próximos pasos:" -ForegroundColor Cyan
Write-Host "   1. Verifica que no hay .env en GitHub" -ForegroundColor White
Write-Host "   2. Agrega descripción en GitHub" -ForegroundColor White
Write-Host "   3. Agrega topics: fastapi, react-native, nextjs, ai" -ForegroundColor White
Write-Host ""



