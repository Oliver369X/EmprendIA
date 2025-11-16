"""
Verificar conexión a bases de datos
"""
import sys
from pathlib import Path
import os

# Configurar encoding UTF-8 para Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Agregar backend al path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

import asyncio
from config import settings, logger

print("\n" + "="*60)
print("🔍 VERIFICANDO CONFIGURACIÓN DE BASES DE DATOS")
print("="*60)

print(f"\n📋 Configuración en .env:")
print(f"  DATABASE_URL: {settings.DATABASE_URL}")
print(f"  MONGODB_URL: {settings.MONGODB_URL}")
print(f"  REDIS_URL: {settings.REDIS_URL or 'No configurado (opcional)'}")

async def test_connections():
    """Probar conexiones a las bases de datos"""
    
    # Test PostgreSQL
    print("\n" + "="*60)
    print("TEST 1: PostgreSQL")
    print("="*60)
    try:
        from database.postgres import init_db, close_db
        await init_db()
        print("✅ PostgreSQL conectado exitosamente")
        print(f"   URL: {settings.DATABASE_URL}")
        await close_db()
    except Exception as e:
        print(f"❌ PostgreSQL falló: {str(e)}")
        print(f"\n⚠️ Verifica que:")
        print(f"   1. Docker esté corriendo: docker ps")
        print(f"   2. Contenedor postgres esté activo")
        print(f"   3. Credenciales en .env sean correctas:")
        print(f"      DATABASE_URL=postgresql://dev_user:dev_password@localhost:5432/bolivia_entrepreneurs")
    
    # Test MongoDB
    print("\n" + "="*60)
    print("TEST 2: MongoDB")
    print("="*60)
    try:
        from database.mongodb import init_mongodb, close_mongodb
        await init_mongodb()
        print("✅ MongoDB conectado exitosamente")
        print(f"   URL: {settings.MONGODB_URL}")
        await close_mongodb()
    except Exception as e:
        print(f"❌ MongoDB falló: {str(e)}")
        print(f"\n⚠️ Verifica que:")
        print(f"   1. Docker esté corriendo: docker ps")
        print(f"   2. Contenedor mongodb esté activo")
        print(f"   3. URL en .env: mongodb://localhost:27017")
    
    # Test Redis (opcional)
    print("\n" + "="*60)
    print("TEST 3: Redis (Opcional)")
    print("="*60)
    if settings.REDIS_URL and settings.REDIS_URL != "":
        try:
            from database.redis_client import init_redis, close_redis
            await init_redis()
            print("✅ Redis conectado exitosamente")
            print(f"   URL: {settings.REDIS_URL}")
            await close_redis()
        except Exception as e:
            print(f"⚠️ Redis no disponible: {str(e)}")
            print(f"   (No crítico - el sistema funciona sin Redis)")
    else:
        print("ℹ️ Redis no configurado (opcional)")

if __name__ == "__main__":
    print(f"\n🚀 Iniciando verificación de bases de datos...")
    
    try:
        asyncio.run(test_connections())
        
        print("\n" + "="*60)
        print("✅ VERIFICACIÓN COMPLETADA")
        print("="*60)
        print("\n💡 Si todo está OK, reinicia el backend:")
        print("   cd backend")
        print("   python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        
    except Exception as e:
        print(f"\n❌ Error fatal: {str(e)}")
        import traceback
        traceback.print_exc()



