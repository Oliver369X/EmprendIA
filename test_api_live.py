"""
TEST API EN VIVO - Prueba el servidor corriendo
"""
import requests
import json
import time
import sys

# Configurar UTF-8 para Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

API_URL = "http://localhost:8000"

def print_header(text):
    """Imprime encabezado"""
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def test_health():
    """Test 1: Health Check"""
    print_header("TEST 1: HEALTH CHECK")
    
    try:
        response = requests.get(f"{API_URL}/api/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print("[OK] Health Check")
            print(f"   Status: {data['status']}")
            print(f"   Version: {data['version']}")
            print(f"   Agentes activos: {len(data['services']['agents'])}")
            return True
        else:
            print(f"[FAIL] Status code: {response.status_code}")
            return False
    
    except requests.exceptions.ConnectionError:
        print("[FAIL] Servidor no está corriendo")
        print("   Ejecuta: python start.py")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {str(e)}")
        return False

def test_agents_status():
    """Test 2: Estado de Agentes"""
    print_header("TEST 2: ESTADO DE AGENTES")
    
    try:
        response = requests.get(f"{API_URL}/api/agents/status", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Total de agentes: {data['total_agents']}")
            
            for agent in data['agents']:
                print(f"   [{agent['status'].upper()}] {agent['name']}")
                print(f"      Rol: {agent['role']}")
                print(f"      Capacidades: {', '.join(agent['capabilities'][:3])}")
            
            return True
        else:
            print(f"[FAIL] Status code: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"[FAIL] Error: {str(e)}")
        return False

def test_query_simple():
    """Test 3: Consulta Simple"""
    print_header("TEST 3: CONSULTA SIMPLE (API REAL)")
    
    query = "¿Cuánto presupuesto necesito para un restaurante?"
    
    print(f"Query: \"{query}\"")
    print("Procesando con Gemini...\n")
    
    try:
        start_time = time.time()
        
        response = requests.post(
            f"{API_URL}/api/query",
            json={
                "query": query,
                "entrepreneur_id": "api_test_user"
            },
            timeout=30
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"[OK] Consulta procesada en {processing_time:.2f}s")
            print(f"   Status: {data['status']}")
            print(f"   Intención: {data['query_intent']}")
            print(f"   Agentes usados: {', '.join(data['agent_insights'].keys())}")
            
            # Mostrar respuesta resumida
            for agent_name, insights in data['agent_insights'].items():
                response_text = insights.get('response', '')
                preview = response_text[:200] + "..." if len(response_text) > 200 else response_text
                print(f"\n   {agent_name.upper()}:")
                print(f"   {preview}")
            
            print(f"\n   Recomendaciones: {len(data.get('recommendations', []))}")
            for rec in data.get('recommendations', [])[:3]:
                print(f"   - {rec}")
            
            return True
        else:
            print(f"[FAIL] Status code: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    
    except Exception as e:
        print(f"[FAIL] Error: {str(e)}")
        return False

def test_query_complex():
    """Test 4: Consulta Compleja Multi-Agente"""
    print_header("TEST 4: CONSULTA COMPLEJA (MULTI-AGENTE)")
    
    query = "Quiero abrir un restaurante con 20,000 Bs. Dame plan completo con análisis financiero, de mercado y legal."
    
    print(f"Query: \"{query}\"")
    print("Procesando con múltiples agentes en paralelo...\n")
    
    try:
        start_time = time.time()
        
        response = requests.post(
            f"{API_URL}/api/query",
            json={
                "query": query,
                "entrepreneur_id": "complex_test_user"
            },
            timeout=60
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"[OK] Consulta compleja procesada en {processing_time:.2f}s")
            print(f"   Agentes activados: {len(data['agent_insights'])}")
            
            for agent_name in data['agent_insights'].keys():
                print(f"   - {agent_name.upper()}")
            
            print(f"\n   Total recomendaciones: {len(data.get('recommendations', []))}")
            print(f"   Próximos pasos: {len(data.get('next_steps', []))}")
            
            return True
        else:
            print(f"[FAIL] Status code: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"[FAIL] Error: {str(e)}")
        return False

def test_different_intents():
    """Test 5: Diferentes Tipos de Consultas"""
    print_header("TEST 5: DIFERENTES TIPOS DE CONSULTAS")
    
    test_queries = [
        ("¿Cuál es el precio de la carne en La Paz?", "Market Agent"),
        ("¿Cómo formalizo mi negocio?", "Regulatory Agent"),
        ("Crea una tarea para revisar inventario", "Tasks Agent"),
        ("¿Dónde abrir mi negocio en Santa Cruz?", "Location Agent")
    ]
    
    passed = 0
    for query, expected_agent in test_queries:
        try:
            print(f"\nQuery: \"{query}\"")
            print(f"Esperado: {expected_agent}")
            
            response = requests.post(
                f"{API_URL}/api/query",
                json={"query": query, "entrepreneur_id": "test"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                agents_used = list(data['agent_insights'].keys())
                print(f"   [OK] Agentes: {', '.join(agents_used)}")
                passed += 1
            else:
                print(f"   [FAIL] Status: {response.status_code}")
        
        except Exception as e:
            print(f"   [FAIL] Error: {str(e)}")
        
        time.sleep(2)  # Pausa entre consultas
    
    print(f"\n{'='*70}")
    print(f"Passed: {passed}/{len(test_queries)}")
    print(f"{'='*70}")
    
    return passed == len(test_queries)

def main():
    """Función principal"""
    print("\n" + "#"*70)
    print("  TEST API EN VIVO - Sistema Multi-Agente Bolivia")
    print("  Servidor debe estar corriendo en http://localhost:8000")
    print("#"*70)
    
    # Esperar a que el servidor esté listo
    print("\nVerificando servidor...")
    max_retries = 10
    for i in range(max_retries):
        try:
            requests.get(f"{API_URL}/api/health", timeout=2)
            print("[OK] Servidor está listo!\n")
            break
        except:
            if i < max_retries - 1:
                print(f"   Esperando servidor... ({i+1}/{max_retries})")
                time.sleep(2)
            else:
                print("\n[FAIL] Servidor no responde")
                print("   Ejecuta: python start.py")
                return
    
    # Ejecutar tests
    results = []
    
    results.append(("Health Check", test_health()))
    results.append(("Agents Status", test_agents_status()))
    results.append(("Consulta Simple", test_query_simple()))
    results.append(("Consulta Compleja", test_query_complex()))
    results.append(("Diferentes Intents", test_different_intents()))
    
    # Resumen final
    print_header("RESUMEN FINAL")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "[OK]" if result else "[FAIL]"
        print(f"{status} {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests pasados ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 ¡TODOS LOS TESTS PASARON!")
        print("   Sistema funcionando perfectamente")
    else:
        print(f"\n⚠️  {total-passed} tests fallaron")
        print("   Revisa los logs arriba")
    
    print(f"\n{'='*70}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTests interrumpidos")
    except Exception as e:
        print(f"\nError fatal: {str(e)}")


