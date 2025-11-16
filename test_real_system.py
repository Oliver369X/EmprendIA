"""
TEST REAL DEL SISTEMA COMPLETO
Usa la API real de Gemini - NO simulaciones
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

from config import settings, logger
from services.orchestrator import MultiAgentOrchestrator
from services.tools.financial_tools import FinancialTools
from services.tools.market_tools import MarketTools
from services.tools.regulatory_tools import RegulatoryTools
from services.tools.tasks_tools import TasksTools
from services.tools.location_tools import LocationTools


class SystemTester:
    """Tester del sistema completo"""
    
    def __init__(self):
        self.results = {
            "passed": 0,
            "failed": 0,
            "errors": []
        }
        self.orchestrator = None
    
    def print_header(self, text):
        """Imprime encabezado"""
        print(f"\n{'='*70}")
        print(f"  {text}")
        print(f"{'='*70}\n")
    
    def print_test(self, name, status, details=""):
        """Imprime resultado de test"""
        icon = "✅" if status == "PASS" else "❌"
        print(f"{icon} {name}")
        if details:
            print(f"   → {details}")
        
        if status == "PASS":
            self.results["passed"] += 1
        else:
            self.results["failed"] += 1
            self.results["errors"].append(name)
    
    def test_1_environment(self):
        """Test 1: Verificar configuración"""
        self.print_header("TEST 1: CONFIGURACIÓN DEL ENTORNO")
        
        # Verificar Gemini API Key
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here":
            self.print_test(
                "Gemini API Key configurado",
                "PASS",
                f"Key: {settings.GEMINI_API_KEY[:10]}..."
            )
        else:
            self.print_test(
                "Gemini API Key configurado",
                "FAIL",
                "API Key no configurado en .env"
            )
            return False
        
        # Verificar archivos de datos
        if Path("data/bolivia_prices.json").exists():
            self.print_test("Datos de precios Bolivia", "PASS")
        else:
            self.print_test("Datos de precios Bolivia", "FAIL")
        
        if Path("data/microcredit_banks.json").exists():
            self.print_test("Datos de microcréditos", "PASS")
        else:
            self.print_test("Datos de microcréditos", "FAIL")
        
        return True
    
    def test_2_tools_financial(self):
        """Test 2: Herramientas Financieras"""
        self.print_header("TEST 2: HERRAMIENTAS FINANCIERAS")
        
        tools = FinancialTools()
        
        try:
            # Test: calculate_budget
            result = tools.calculate_budget(
                categories=["alquiler", "equipo", "stock"],
                amounts=[3500, 8000, 5000]
            )
            
            if result.get("total_investment") == 16500:
                self.print_test(
                    "calculate_budget()",
                    "PASS",
                    f"Total: Bs. {result['total_investment']}"
                )
            else:
                self.print_test("calculate_budget()", "FAIL", str(result))
        except Exception as e:
            self.print_test("calculate_budget()", "FAIL", str(e))
        
        try:
            # Test: simulate_loan
            result = tools.simulate_loan(
                monto=10000,
                plazo_meses=36,
                banco="FIE"
            )
            
            if "cuota_mensual" in result and result.get("banco") == "Banco FIE":
                self.print_test(
                    "simulate_loan()",
                    "PASS",
                    f"Cuota: Bs. {result['cuota_mensual']}/mes"
                )
            else:
                self.print_test("simulate_loan()", "FAIL", str(result))
        except Exception as e:
            self.print_test("simulate_loan()", "FAIL", str(e))
        
        try:
            # Test: calculate_taxes
            result = tools.calculate_taxes(
                monthly_sales=15000,
                monthly_costs=8500,
                business_type="S.R.L."
            )
            
            if "monthly_taxes" in result:
                self.print_test(
                    "calculate_taxes()",
                    "PASS",
                    f"IVA: Bs. {result['monthly_taxes']['IVA']}, IT: Bs. {result['monthly_taxes']['IT']}"
                )
            else:
                self.print_test("calculate_taxes()", "FAIL", str(result))
        except Exception as e:
            self.print_test("calculate_taxes()", "FAIL", str(e))
        
        try:
            # Test: recommend_legal_structure
            result = tools.recommend_legal_structure(
                business_type="restaurant",
                initial_capital=20000,
                num_partners=1
            )
            
            if "recommended" in result:
                self.print_test(
                    "recommend_legal_structure()",
                    "PASS",
                    f"Recomendado: {result['recommended']}"
                )
            else:
                self.print_test("recommend_legal_structure()", "FAIL", str(result))
        except Exception as e:
            self.print_test("recommend_legal_structure()", "FAIL", str(e))
    
    def test_3_tools_market(self):
        """Test 3: Herramientas de Mercado"""
        self.print_header("TEST 3: HERRAMIENTAS DE MERCADO")
        
        tools = MarketTools()
        
        try:
            # Test: get_product_price
            result = tools.get_product_price(
                product="pan",
                city="La Paz"
            )
            
            if "current_price" in result:
                self.print_test(
                    "get_product_price()",
                    "PASS",
                    f"Precio: {result['current_price']} {result['currency']}"
                )
            else:
                self.print_test("get_product_price()", "FAIL", str(result))
        except Exception as e:
            self.print_test("get_product_price()", "FAIL", str(e))
        
        try:
            # Test: analyze_competition
            result = tools.analyze_competition(
                product="restaurant",
                city="Santa Cruz",
                radius_km=2
            )
            
            if "competitors_found" in result:
                self.print_test(
                    "analyze_competition()",
                    "PASS",
                    f"Competidores: {result['competitors_found']}"
                )
            else:
                self.print_test("analyze_competition()", "FAIL", str(result))
        except Exception as e:
            self.print_test("analyze_competition()", "FAIL", str(e))
        
        try:
            # Test: get_seasonal_trends
            result = tools.get_seasonal_trends(product="restaurant")
            
            if "best_months" in result:
                self.print_test(
                    "get_seasonal_trends()",
                    "PASS",
                    f"Mejores meses: {', '.join(result['best_months'])}"
                )
            else:
                self.print_test("get_seasonal_trends()", "FAIL", str(result))
        except Exception as e:
            self.print_test("get_seasonal_trends()", "FAIL", str(e))
        
        try:
            # Test: compare_prices
            result = tools.compare_prices(
                product="pan",
                cities=["La Paz", "Santa Cruz"]
            )
            
            if "comparison" in result:
                self.print_test(
                    "compare_prices()",
                    "PASS",
                    f"Ciudad más barata: {result['cheapest_city']}"
                )
            else:
                self.print_test("compare_prices()", "FAIL", str(result))
        except Exception as e:
            self.print_test("compare_prices()", "FAIL", str(e))
    
    def test_4_tools_regulatory(self):
        """Test 4: Herramientas Regulatorias"""
        self.print_header("TEST 4: HERRAMIENTAS REGULATORIAS")
        
        tools = RegulatoryTools()
        
        try:
            # Test: get_formalization_steps
            result = tools.get_formalization_steps(business_type="S.R.L.")
            
            if "total_steps" in result and result["total_steps"] == 9:
                self.print_test(
                    "get_formalization_steps()",
                    "PASS",
                    f"9 pasos, {result['estimated_duration_days']} días"
                )
            else:
                self.print_test("get_formalization_steps()", "FAIL", str(result))
        except Exception as e:
            self.print_test("get_formalization_steps()", "FAIL", str(e))
        
        try:
            # Test: calculate_registration_costs
            result = tools.calculate_registration_costs(
                structure="S.R.L.",
                city="Santa Cruz"
            )
            
            if "total_estimated" in result:
                self.print_test(
                    "calculate_registration_costs()",
                    "PASS",
                    f"Total: Bs. {result['total_estimated']}"
                )
            else:
                self.print_test("calculate_registration_costs()", "FAIL", str(result))
        except Exception as e:
            self.print_test("calculate_registration_costs()", "FAIL", str(e))
        
        try:
            # Test: get_compliance_calendar
            result = tools.get_compliance_calendar(year=2025, nit_last_digit=5)
            
            if "monthly_obligations" in result:
                self.print_test(
                    "get_compliance_calendar()",
                    "PASS",
                    f"Obligaciones: {len(result['monthly_obligations'])} meses"
                )
            else:
                self.print_test("get_compliance_calendar()", "FAIL", str(result))
        except Exception as e:
            self.print_test("get_compliance_calendar()", "FAIL", str(e))
    
    def test_5_tools_tasks_location(self):
        """Test 5: Herramientas Tasks y Location"""
        self.print_header("TEST 5: HERRAMIENTAS TASKS & LOCATION")
        
        # Tasks Tools
        tasks_tools = TasksTools()
        
        try:
            result = tasks_tools.create_task(
                description="Pagar IVA",
                due_date="2025-11-30",
                priority="high"
            )
            
            if result.get("success"):
                self.print_test(
                    "create_task()",
                    "PASS",
                    f"Task ID: {result['task']['task_id'][:8]}..."
                )
            else:
                self.print_test("create_task()", "FAIL", str(result))
        except Exception as e:
            self.print_test("create_task()", "FAIL", str(e))
        
        # Location Tools
        location_tools = LocationTools()
        
        try:
            result = location_tools.find_commercial_zones(
                budget=800,
                business_type="restaurant",
                city="Santa Cruz"
            )
            
            if "zones_found" in result or "nearest_options" in result:
                zones = result.get("zones_found", len(result.get("nearest_options", [])))
                self.print_test(
                    "find_commercial_zones()",
                    "PASS",
                    f"Zonas encontradas: {zones}"
                )
            else:
                self.print_test("find_commercial_zones()", "FAIL", str(result))
        except Exception as e:
            self.print_test("find_commercial_zones()", "FAIL", str(e))
    
    async def test_6_orchestrator_real(self):
        """Test 6: Orchestrator con consultas REALES"""
        self.print_header("TEST 6: ORCHESTRATOR - CONSULTAS REALES CON GEMINI")
        
        try:
            self.orchestrator = MultiAgentOrchestrator()
            self.print_test("Orchestrator inicializado", "PASS")
        except Exception as e:
            self.print_test("Orchestrator inicializado", "FAIL", str(e))
            return
        
        # Consultas de prueba REALES
        test_queries = [
            {
                "query": "¿Cuánto presupuesto necesito para un restaurante?",
                "expected_agents": ["financial"],
                "name": "Consulta Financiera Simple"
            },
            {
                "query": "¿Cuál es el precio del pan en La Paz?",
                "expected_agents": ["market"],
                "name": "Consulta de Mercado"
            },
            {
                "query": "¿Cómo formalizo mi negocio?",
                "expected_agents": ["regulatory"],
                "name": "Consulta Regulatoria"
            },
            {
                "query": "Quiero abrir un restaurante con 20,000 Bs. Dame plan completo.",
                "expected_agents": ["financial", "regulatory", "location"],
                "name": "Consulta Compleja Multi-Agente"
            }
        ]
        
        for test_case in test_queries:
            try:
                print(f"\n🤖 Probando: {test_case['name']}")
                print(f"   Query: \"{test_case['query']}\"")
                
                start_time = datetime.now()
                
                # LLAMADA REAL A LA API
                result = await self.orchestrator.process_user_query(
                    query=test_case["query"],
                    entrepreneur_id="test_real_user"
                )
                
                end_time = datetime.now()
                processing_time = (end_time - start_time).total_seconds()
                
                # Verificar resultado
                if result.get("status") == "success":
                    agents_used = list(result.get("agent_insights", {}).keys())
                    
                    self.print_test(
                        test_case['name'],
                        "PASS",
                        f"Tiempo: {processing_time:.2f}s | Agentes: {', '.join(agents_used)}"
                    )
                    
                    # Mostrar respuesta resumida
                    print(f"   📊 Respuesta:")
                    for agent_name, insights in result.get("agent_insights", {}).items():
                        response_preview = str(insights.get("response", ""))[:150]
                        print(f"      {agent_name}: {response_preview}...")
                    
                    if result.get("recommendations"):
                        print(f"   ✅ Recomendaciones: {len(result['recommendations'])}")
                
                else:
                    self.print_test(
                        test_case['name'],
                        "FAIL",
                        f"Status: {result.get('status', 'unknown')}"
                    )
                
                # Pausa entre consultas
                await asyncio.sleep(2)
            
            except Exception as e:
                self.print_test(
                    test_case['name'],
                    "FAIL",
                    f"Error: {str(e)}"
                )
    
    async def test_7_agents_individual(self):
        """Test 7: Cada agente individualmente con Gemini"""
        self.print_header("TEST 7: AGENTES INDIVIDUALES (REAL API CALLS)")
        
        from services.agents.financial_agent import FinancialAgent
        from services.agents.market_agent import MarketAgent
        from services.agents.regulatory_agent import RegulatoryAgent
        from services.agents.tasks_agent import TasksAgent
        from services.agents.location_agent import LocationAgent
        
        agents_tests = [
            (FinancialAgent(), "Financial Agent", "Calcula presupuesto para restaurante con 20k"),
            (MarketAgent(), "Market Agent", "Analiza precios de carne en Santa Cruz"),
            (RegulatoryAgent(), "Regulatory Agent", "Explica proceso formalización S.R.L."),
            (TasksAgent(), "Tasks Agent", "Crea plan de tareas para nuevo negocio"),
            (LocationAgent(), "Location Agent", "Recomienda zona para restaurante en Santa Cruz")
        ]
        
        for agent_instance, agent_name, test_query in agents_tests:
            try:
                print(f"\n🤖 Probando {agent_name}...")
                print(f"   Query: \"{test_query}\"")
                
                start_time = datetime.now()
                
                # LLAMADA REAL
                result = await agent_instance.process_query(test_query)
                
                end_time = datetime.now()
                processing_time = (end_time - start_time).total_seconds()
                
                if "error" not in result and result.get("response"):
                    response_preview = str(result.get("response", ""))[:200]
                    self.print_test(
                        f"{agent_name}",
                        "PASS",
                        f"Tiempo: {processing_time:.2f}s"
                    )
                    print(f"   📝 Respuesta: {response_preview}...")
                else:
                    self.print_test(f"{agent_name}", "FAIL", str(result))
                
                await asyncio.sleep(1)  # Pausa entre llamadas
            
            except Exception as e:
                self.print_test(f"{agent_name}", "FAIL", str(e))
    
    def test_8_gemini_connection(self):
        """Test 8: Conexión directa con Gemini"""
        self.print_header("TEST 8: CONEXIÓN GEMINI API")
        
        try:
            import google.generativeai as genai
            
            # Configurar
            genai.configure(api_key=settings.GEMINI_API_KEY)
            
            # Crear modelo
            model = genai.GenerativeModel("gemini-2.5-pro")
            
            # Test simple
            response = model.generate_content("Di 'Hola' en español")
            
            if response.text and "hola" in response.text.lower():
                self.print_test(
                    "Gemini API Connection",
                    "PASS",
                    f"Respuesta: {response.text[:100]}"
                )
            else:
                self.print_test("Gemini API Connection", "FAIL", "Sin respuesta")
        
        except Exception as e:
            self.print_test("Gemini API Connection", "FAIL", str(e))
    
    def print_summary(self):
        """Imprime resumen final"""
        self.print_header("RESUMEN DE TESTS")
        
        total = self.results["passed"] + self.results["failed"]
        success_rate = (self.results["passed"] / total * 100) if total > 0 else 0
        
        print(f"✅ Tests Exitosos: {self.results['passed']}")
        print(f"❌ Tests Fallidos: {self.results['failed']}")
        print(f"📊 Tasa de Éxito: {success_rate:.1f}%")
        
        if self.results["failed"] > 0:
            print(f"\n❌ Tests fallidos:")
            for error in self.results["errors"]:
                print(f"   - {error}")
        
        print(f"\n{'='*70}")
        
        if success_rate >= 80:
            print("🎉 ¡SISTEMA FUNCIONANDO CORRECTAMENTE!")
        elif success_rate >= 60:
            print("⚠️  Sistema mayormente funcional - revisa errores")
        else:
            print("❌ Sistema con problemas - revisar configuración")
        
        print(f"{'='*70}\n")
    
    async def run_all_tests(self):
        """Ejecuta todos los tests"""
        print(f"\n{'#'*70}")
        print(f"  TEST COMPLETO DEL SISTEMA MULTI-AGENTE BOLIVIA")
        print(f"  Usando API REAL de Gemini (NO simulaciones)")
        print(f"  Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'#'*70}")
        
        # Test 1: Entorno
        if not self.test_1_environment():
            print("\n❌ DETENIDO: Configura GEMINI_API_KEY en backend/.env")
            return
        
        # Test 2: Financial Tools
        self.test_2_tools_financial()
        
        # Test 3: Market Tools
        self.test_3_tools_market()
        
        # Test 4: Regulatory Tools
        self.test_4_tools_regulatory()
        
        # Test 5: Tasks & Location Tools
        self.test_5_tools_tasks_location()
        
        # Test 6: Conexión Gemini
        self.test_8_gemini_connection()
        
        # Test 7: Agentes individuales (REAL API)
        await self.test_7_agents_individual()
        
        # Test 8: Orchestrator completo (REAL API)
        await self.test_6_orchestrator_real()
        
        # Resumen
        self.print_summary()


async def main():
    """Función principal"""
    tester = SystemTester()
    await tester.run_all_tests()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrumpidos por usuario")
    except Exception as e:
        print(f"\n❌ Error fatal: {str(e)}")
        import traceback
        traceback.print_exc()

