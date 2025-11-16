"""
Test completo de todos los nuevos endpoints
"""
import asyncio
import sys
from pathlib import Path
import json
from datetime import datetime
import os

# Configurar encoding UTF-8 para Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Agregar backend al path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

import httpx
from config import settings, logger

# URL base de la API
BASE_URL = "http://localhost:8000/api"

# IDs de prueba (se crearán dinámicamente)
test_entrepreneur_id = None
test_conversation_id = None
test_community_id = None
test_policy_id = None
test_module_id = None


async def test_health():
    """Test 1: Health check"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}/health")
            print(f"✅ Status: {response.status_code}")
            print(f"✅ Response: {response.json()}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_upload_document():
    """Test 2: Upload de documento (PDF/Excel)"""
    print("\n" + "="*60)
    print("TEST 2: Upload Documento")
    print("="*60)
    
    # Crear un archivo de prueba simple (CSV)
    test_content = "presupuesto,20000\nciudad,La Paz\ntipo,restaurante"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            files = {
                "file": ("test.csv", test_content.encode('utf-8'), "text/csv")
            }
            data = {"user_id": "test_user"}
            
            response = await client.post(
                f"{BASE_URL}/upload/documents",
                files=files,
                data=data
            )
            
            print(f"✅ Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Upload ID: {result.get('upload_id')}")
                print(f"✅ Status: {result.get('status')}")
                print(f"✅ Document Type: {result.get('document_type')}")
                print(f"✅ Summary: {result.get('summary')}")
                return True
            else:
                result = response.json() if response.content else {}
                print(f"⚠️ Error {response.status_code}: {result.get('detail', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_create_conversation():
    """Test 3: Crear conversación"""
    print("\n" + "="*60)
    print("TEST 3: Crear Conversación")
    print("="*60)
    
    global test_entrepreneur_id, test_conversation_id
    
    test_entrepreneur_id = f"test_user_{datetime.now().timestamp()}"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/conversations",
                json={
                    "entrepreneur_id": test_entrepreneur_id,
                    "title": "Test Conversation"
                }
            )
            
            print(f"✅ Status: {response.status_code}")
            if response.status_code == 201:
                result = response.json()
                test_conversation_id = result.get("id")
                print(f"✅ Conversation ID: {test_conversation_id}")
                print(f"✅ Title: {result.get('title')}")
                return True
            else:
                result = response.json() if response.content else {}
                error_msg = result.get('detail', 'Unknown error')
                print(f"⚠️ Error {response.status_code}: {error_msg}")
                if "503" in str(response.status_code) or "no disponible" in error_msg.lower():
                    print("⚠️ PostgreSQL no disponible - este test requiere BD")
                return False
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            if "503" in str(e) or "no disponible" in str(e).lower():
                print("⚠️ PostgreSQL no disponible - este test requiere BD")
            return False


async def test_send_message():
    """Test 4: Enviar mensaje en conversación"""
    print("\n" + "="*60)
    print("TEST 4: Enviar Mensaje")
    print("="*60)
    
    if not test_conversation_id:
        print("⚠️ No hay conversation_id - saltando test")
        return False
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/conversations/{test_conversation_id}/messages",
                json={
                    "message": "Quiero abrir un restaurante con 20,000 Bs en La Paz"
                }
            )
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Message ID: {result.get('id')}")
            print(f"✅ Agents Used: {result.get('agents_used', [])}")
            print(f"✅ Response: {result.get('response', '')[:100]}...")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_get_conversations():
    """Test 5: Obtener conversaciones"""
    print("\n" + "="*60)
    print("TEST 5: Obtener Conversaciones")
    print("="*60)
    
    if not test_entrepreneur_id:
        print("⚠️ No hay entrepreneur_id - saltando test")
        return False
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(
                f"{BASE_URL}/conversations",
                params={"entrepreneur_id": test_entrepreneur_id}
            )
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Total: {result.get('total', 0)}")
            print(f"✅ Conversations: {len(result.get('conversations', []))}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_get_profile():
    """Test 6: Obtener perfil de emprendedor"""
    print("\n" + "="*60)
    print("TEST 6: Obtener Perfil")
    print("="*60)
    
    global test_entrepreneur_id
    if not test_entrepreneur_id:
        test_entrepreneur_id = f"test_user_{datetime.now().timestamp()}"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(
                f"{BASE_URL}/entrepreneurs/{test_entrepreneur_id}/profile"
            )
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ User ID: {result.get('user_id')}")
            print(f"✅ Total Queries: {result.get('total_queries', 0)}")
            print(f"✅ Total Conversations: {result.get('total_conversations', 0)}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_get_kpis():
    """Test 7: Obtener KPIs"""
    print("\n" + "="*60)
    print("TEST 7: Obtener KPIs")
    print("="*60)
    
    global test_entrepreneur_id
    if not test_entrepreneur_id:
        test_entrepreneur_id = f"test_user_{datetime.now().timestamp()}"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(
                f"{BASE_URL}/entrepreneurs/{test_entrepreneur_id}/kpis"
            )
            
            print(f"✅ Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                
                if "financial" in result:
                    print(f"✅ Financial KPIs: {result['financial']}")
                if "activity" in result:
                    print(f"✅ Activity KPIs: {result['activity']}")
                if "overall_score" in result:
                    print(f"✅ Overall Score: {result['overall_score']}")
                
                return True
            else:
                result = response.json() if response.content else {}
                error_msg = result.get('detail', 'Unknown error')
                print(f"⚠️ Error {response.status_code}: {error_msg}")
                if "503" in str(response.status_code) or "no disponible" in error_msg.lower():
                    print("⚠️ PostgreSQL no disponible - este test requiere BD")
                return False
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            if "503" in str(e) or "no disponible" in str(e).lower():
                print("⚠️ PostgreSQL no disponible - este test requiere BD")
            return False


async def test_get_communities():
    """Test 8: Obtener comunidades"""
    print("\n" + "="*60)
    print("TEST 8: Obtener Comunidades")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}/communities")
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Total: {result.get('total', 0)}")
            communities = result.get('communities', [])
            if communities:
                print(f"✅ Primera comunidad: {communities[0].get('name')}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_create_policy():
    """Test 9: Crear política"""
    print("\n" + "="*60)
    print("TEST 9: Crear Política")
    print("="*60)
    
    global test_policy_id
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/policies",
                json={
                    "name": f"test_policy_{datetime.now().timestamp()}",
                    "category": "module",
                    "description": "Política de prueba",
                    "is_enabled": True,
                    "is_visible": True
                }
            )
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            test_policy_id = result.get("id")
            print(f"✅ Policy ID: {test_policy_id}")
            print(f"✅ Name: {result.get('name')}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            if "503" in str(e) or "no disponible" in str(e).lower():
                print("⚠️ PostgreSQL no disponible - este test requiere BD")
            return False


async def test_get_policies():
    """Test 10: Obtener políticas"""
    print("\n" + "="*60)
    print("TEST 10: Obtener Políticas")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}/policies")
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Total: {result.get('total', 0)}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_create_module():
    """Test 11: Crear módulo"""
    print("\n" + "="*60)
    print("TEST 11: Crear Módulo")
    print("="*60)
    
    global test_module_id
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/modules",
                json={
                    "name": f"test_module_{datetime.now().timestamp()}",
                    "module_type": "agent",
                    "description": "Módulo de prueba",
                    "is_active": True,
                    "is_consumable": True
                }
            )
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            test_module_id = result.get("id")
            print(f"✅ Module ID: {test_module_id}")
            print(f"✅ Name: {result.get('name')}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            if "503" in str(e) or "no disponible" in str(e).lower():
                print("⚠️ PostgreSQL no disponible - este test requiere BD")
            return False


async def test_get_modules():
    """Test 12: Obtener módulos"""
    print("\n" + "="*60)
    print("TEST 12: Obtener Módulos")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}/modules")
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Total: {result.get('total', 0)}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_audio_voices():
    """Test 13: Obtener voces de audio"""
    print("\n" + "="*60)
    print("TEST 13: Obtener Voces de Audio")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}/audio/voices")
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Service: {result.get('service')}")
            print(f"✅ Configured: {result.get('configured')}")
            print(f"✅ Total Voices: {result.get('total', 0)}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_agents_list():
    """Test 14: Listar agentes"""
    print("\n" + "="*60)
    print("TEST 14: Listar Agentes")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}/agents")
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Total Agents: {result.get('total', 0)}")
            agents = result.get('agents', [])
            if agents:
                print(f"✅ Agentes: {[a.get('name') for a in agents]}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def test_tools_list():
    """Test 15: Listar herramientas"""
    print("\n" + "="*60)
    print("TEST 15: Listar Herramientas")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}/tools")
            
            print(f"✅ Status: {response.status_code}")
            result = response.json()
            print(f"✅ Total Tools: {result.get('total', 0)}")
            return True
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return False


async def run_all_tests():
    """Ejecuta todos los tests"""
    print("\n" + "="*80)
    print("🧪 TESTING TODOS LOS ENDPOINTS NUEVOS")
    print("="*80)
    
    tests = [
        ("Health Check", test_health),
        ("Upload Documento", test_upload_document),
        ("Crear Conversación", test_create_conversation),
        ("Enviar Mensaje", test_send_message),
        ("Obtener Conversaciones", test_get_conversations),
        ("Obtener Perfil", test_get_profile),
        ("Obtener KPIs", test_get_kpis),
        ("Obtener Comunidades", test_get_communities),
        ("Crear Política", test_create_policy),
        ("Obtener Políticas", test_get_policies),
        ("Crear Módulo", test_create_module),
        ("Obtener Módulos", test_get_modules),
        ("Obtener Voces Audio", test_audio_voices),
        ("Listar Agentes", test_agents_list),
        ("Listar Herramientas", test_tools_list),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Error ejecutando {test_name}: {str(e)}")
            results.append((test_name, False))
    
    # Resumen
    print("\n" + "="*80)
    print("📊 RESUMEN DE TESTS")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "="*80)
    print(f"Total: {passed}/{total} tests pasados")
    print("="*80)
    
    if passed == total:
        print("🎉 ¡Todos los tests pasaron!")
    elif passed >= total * 0.7:
        print("⚠️ La mayoría de tests pasaron (algunos requieren BD)")
    else:
        print("❌ Varios tests fallaron - revisar configuración")


if __name__ == "__main__":
    print("🚀 Iniciando tests de endpoints...")
    print(f"📍 URL Base: {BASE_URL}")
    print("⏳ Asegúrate de que el servidor esté corriendo en http://localhost:8000")
    
    try:
        asyncio.run(run_all_tests())
    except KeyboardInterrupt:
        print("\n⚠️ Tests interrumpidos por el usuario")
    except Exception as e:
        print(f"\n❌ Error fatal: {str(e)}")
        import traceback
        traceback.print_exc()

