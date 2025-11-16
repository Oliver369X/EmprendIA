"""
Tests para el Orchestrator
"""
import pytest
import asyncio
from backend.services.orchestrator import MultiAgentOrchestrator


@pytest.fixture
def orchestrator():
    """Fixture del orchestrator"""
    return MultiAgentOrchestrator()


class TestOrchestrator:
    """Tests del orchestrator"""
    
    def test_orchestrator_initialization(self, orchestrator):
        """Test que el orchestrator se inicializa correctamente"""
        assert orchestrator is not None
        assert orchestrator.financial_agent is not None
        assert orchestrator.market_agent is not None
        assert orchestrator.regulatory_agent is not None
        assert orchestrator.tasks_agent is not None
        assert orchestrator.location_agent is not None
    
    def test_detect_intent_financial(self, orchestrator):
        """Test detección de intención financiera"""
        query = "¿Cuánto presupuesto necesito para abrir un restaurante?"
        intent = orchestrator._detect_intent(query)
        
        assert "FINANCIAL" in intent["main_intent"]
        assert "financial" in intent["agents"]
    
    def test_detect_intent_market(self, orchestrator):
        """Test detección de intención de mercado"""
        query = "¿Cuáles son los precios de la competencia?"
        intent = orchestrator._detect_intent(query)
        
        assert "MARKET" in intent["main_intent"]
        assert "market" in intent["agents"]
    
    def test_detect_intent_comprehensive(self, orchestrator):
        """Test detección de consulta compleja"""
        query = "Quiero abrir un negocio con 20,000 Bs"
        intent = orchestrator._detect_intent(query)
        
        assert intent["is_complex"] == True
        assert len(intent["agents"]) >= 2
    
    @pytest.mark.asyncio
    async def test_process_user_query(self, orchestrator):
        """Test procesamiento de consulta completa"""
        query = "¿Cuánto cuesta formalizar una empresa?"
        result = await orchestrator.process_user_query(query)
        
        assert result["status"] == "success"
        assert "agent_insights" in result
        assert "processing_time" in result


class TestFinancialTools:
    """Tests de herramientas financieras"""
    
    def test_calculate_budget(self):
        """Test cálculo de presupuesto"""
        from backend.services.tools.financial_tools import FinancialTools
        
        tools = FinancialTools()
        result = tools.calculate_budget(
            categories=["alquiler", "equipo"],
            amounts=[3500, 8000]
        )
        
        assert result["total_investment"] == 11500
        assert result["currency"] == "Bs"
        assert "breakdown" in result
    
    def test_simulate_loan(self):
        """Test simulación de préstamo"""
        from backend.services.tools.financial_tools import FinancialTools
        
        tools = FinancialTools()
        result = tools.simulate_loan(
            monto=10000,
            plazo_meses=36,
            banco="FIE"
        )
        
        assert "cuota_mensual" in result
        assert result["banco"] == "Banco FIE"
        assert result["monto_solicitado"] == 10000


class TestMarketTools:
    """Tests de herramientas de mercado"""
    
    def test_get_product_price(self):
        """Test obtener precio de producto"""
        from backend.services.tools.market_tools import MarketTools
        
        tools = MarketTools()
        result = tools.get_product_price(
            product="pan",
            city="La Paz"
        )
        
        assert "current_price" in result
        assert result["currency"] == "Bs"
        assert "trend" in result


# Ejecutar tests:
# pytest tests/test_orchestrator.py -v


