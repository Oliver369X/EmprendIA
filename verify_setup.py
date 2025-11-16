"""
Script de Verificación del Sistema
Verifica que todo esté configurado correctamente
"""
import sys
from pathlib import Path
import os


def print_header(text):
    """Imprime encabezado"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")


def check_python_version():
    """Verifica versión de Python"""
    print("🐍 Verificando Python...")
    
    if sys.version_info >= (3, 10):
        print(f"   ✅ Python {sys.version_info.major}.{sys.version_info.minor} (OK)")
        return True
    else:
        print(f"   ❌ Python {sys.version_info.major}.{sys.version_info.minor} (Requiere 3.10+)")
        return False


def check_files():
    """Verifica archivos críticos"""
    print("\n📁 Verificando archivos...")
    
    critical_files = [
        "requirements.txt",
        "env.example",
        "backend/main.py",
        "backend/config.py",
        "backend/services/orchestrator.py",
        "backend/services/gemini_client.py",
        "data/bolivia_prices.json",
        "data/microcredit_banks.json"
    ]
    
    all_exist = True
    for file_path in critical_files:
        if Path(file_path).exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} (NO ENCONTRADO)")
            all_exist = False
    
    return all_exist


def check_env_file():
    """Verifica archivo .env"""
    print("\n🔧 Verificando configuración...")
    
    env_file = Path("backend/.env")
    
    if not env_file.exists():
        print("   ⚠️  backend/.env NO EXISTE")
        print("   📝 Copia env.example a backend/.env y configura GEMINI_API_KEY")
        return False
    
    print("   ✅ backend/.env existe")
    
    # Verificar GEMINI_API_KEY
    try:
        with open(env_file, "r") as f:
            content = f.read()
            
            if "GEMINI_API_KEY=your_gemini_api_key_here" in content or \
               "GEMINI_API_KEY=" not in content:
                print("   ⚠️  GEMINI_API_KEY no configurado")
                print("   📝 Edita backend/.env y agrega tu Gemini API key")
                return False
            else:
                print("   ✅ GEMINI_API_KEY configurado")
                return True
    
    except Exception as e:
        print(f"   ❌ Error leyendo .env: {str(e)}")
        return False


def check_dependencies():
    """Verifica dependencias instaladas"""
    print("\n📦 Verificando dependencias...")
    
    required_packages = [
        "fastapi",
        "uvicorn",
        "google.generativeai",
        "crewai",
        "sqlalchemy",
        "pydantic"
    ]
    
    all_installed = True
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} (NO INSTALADO)")
            all_installed = False
    
    if not all_installed:
        print("\n   💡 Instala dependencias con:")
        print("      pip install -r requirements.txt")
    
    return all_installed


def check_directories():
    """Verifica directorios necesarios"""
    print("\n📂 Verificando directorios...")
    
    directories = ["uploads", "logs", "data"]
    
    for dir_name in directories:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir(parents=True)
            print(f"   ✅ {dir_name}/ creado")
        else:
            print(f"   ✅ {dir_name}/ existe")
    
    return True


def main():
    """Función principal"""
    print_header("VERIFICACIÓN DEL SISTEMA MULTI-AGENTE BOLIVIA")
    
    results = {
        "Python": check_python_version(),
        "Archivos": check_files(),
        "Configuración": check_env_file(),
        "Dependencias": check_dependencies(),
        "Directorios": check_directories()
    }
    
    # Resumen
    print_header("RESUMEN")
    
    all_ok = all(results.values())
    
    for check, status in results.items():
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {check}: {'OK' if status else 'REQUIERE ATENCIÓN'}")
    
    print("")
    
    if all_ok:
        print("🎉 ¡TODO LISTO!")
        print("")
        print("Siguiente paso:")
        print("   python start.py")
        print("")
        print("O:")
        print("   cd backend")
        print("   python -m uvicorn main:app --reload")
        print("")
        print("Luego visita: http://localhost:8000/docs")
    else:
        print("⚠️  Hay configuraciones pendientes")
        print("")
        print("Revisa los puntos marcados con ❌ arriba")
        print("Ver QUICK_START.md para más detalles")
    
    print("")
    
    return 0 if all_ok else 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\n❌ Error inesperado: {str(e)}")
        sys.exit(1)


