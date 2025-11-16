"""
Script de inicio para Sistema Multi-Agente Bolivia
Compatible con Windows/Linux/Mac
"""
import os
import sys
from pathlib import Path


def main():
    """Script principal de inicio"""
    
    print("🚀 Iniciando Sistema Multi-Agente Bolivia...")
    print("")
    
    # Verificar Python version
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ requerido")
        print(f"   Versión actual: {sys.version_info.major}.{sys.version_info.minor}")
        sys.exit(1)
    
    # Verificar que existe .env
    env_file = Path("backend/.env")
    env_example = Path("env.example")
    
    if not env_file.exists():
        print("⚠️  Archivo .env no encontrado")
        
        if env_example.exists():
            print("📋 Copiando env.example a backend/.env...")
            import shutil
            shutil.copy(env_example, env_file)
            print("✅ Archivo .env creado")
        else:
            print("❌ env.example no encontrado")
            sys.exit(1)
        
        print("")
        print("⚠️  IMPORTANTE: Edita backend/.env y configura:")
        print("   - GEMINI_API_KEY (obligatorio)")
        print("   - DATABASE_URL (opcional)")
        print("   - MONGODB_URL (opcional)")
        print("   - REDIS_URL (opcional)")
        print("")
        input("Presiona Enter cuando hayas configurado .env...")
    
    # Verificar que existe GEMINI_API_KEY
    from dotenv import load_dotenv
    load_dotenv("backend/.env")
    
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key or gemini_key == "your_gemini_api_key_here":
        print("")
        print("❌ GEMINI_API_KEY no configurado en .env")
        print("")
        print("📝 Pasos para obtener tu API key:")
        print("   1. Visita: https://makersuite.google.com/app/apikey")
        print("   2. Crea una cuenta (gratis)")
        print("   3. Genera API key")
        print("   4. Copia el key en backend/.env")
        print("")
        sys.exit(1)
    
    # Crear directorios necesarios
    print("📁 Creando directorios...")
    Path("uploads").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    print("✅ Directorios creados")
    
    # Verificar dependencias
    print("")
    print("📦 Verificando dependencias...")
    try:
        import fastapi
        import uvicorn
        import google.generativeai
        print("✅ Dependencias principales OK")
    except ImportError as e:
        print(f"⚠️  Dependencia faltante: {e}")
        print("Instalando dependencias...")
        os.system("pip install -r requirements.txt")
    
    print("")
    print("✅ Sistema listo!")
    print("")
    print("🌐 Iniciando servidor FastAPI...")
    print("   URL: http://localhost:8000")
    print("   Docs: http://localhost:8000/docs")
    print("")
    print("Para detener: Ctrl+C")
    print("")
    
    # Cambiar al directorio backend
    os.chdir("backend")
    
    # Iniciar FastAPI
    os.system("python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Servidor detenido")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


