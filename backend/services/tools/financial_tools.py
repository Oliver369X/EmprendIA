"""
Financial Tools - Herramientas del Agente Financiero
"""
from typing import Dict, List, Optional
import json
from pathlib import Path

from config import logger


class FinancialTools:
    """Herramientas para análisis financiero en Bolivia"""
    
    def __init__(self):
        # Cargar datos de microcréditos
        self.microcredit_data = self._load_microcredit_data()
        
        # Tasas de impuestos Bolivia
        self.tax_rates = {
            "IVA": 0.13,  # 13%
            "IT": 0.03,   # 3%
            "IUE": 0.25   # 25%
        }
    
    def _load_microcredit_data(self) -> Dict:
        """Cargar datos de microcréditos"""
        try:
            data_path = Path("data/microcredit_banks.json")
            if data_path.exists():
                with open(data_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            else:
                logger.warning("Archivo de microcréditos no encontrado, usando datos por defecto")
                return self._default_microcredit_data()
        except Exception as e:
            logger.error(f"Error cargando datos de microcréditos: {str(e)}")
            return self._default_microcredit_data()
    
    def _default_microcredit_data(self) -> Dict:
        """Datos por defecto de microcréditos"""
        return {
            "FIE": {
                "name": "Banco FIE",
                "rate_microenterprise": 0.115,
                "rate_small_business": 0.07,
                "min_amount": 5000,
                "max_amount": 500000,
                "max_term_months": 60,
                "requirements": [
                    "Negocio mínimo 6 meses operación",
                    "Capacidad de pago demostrada",
                    "Documento identidad vigente"
                ]
            },
            "Prodem": {
                "name": "Banco Prodem",
                "rate_microenterprise": 0.10,
                "rate_small_business": 0.07,
                "min_amount": 10000,
                "max_amount": 300000,
                "max_term_months": 60,
                "requirements": [
                    "Formalización requerida",
                    "NIT",
                    "Referencias comerciales"
                ]
            },
            "Union": {
                "name": "Banco Unión",
                "rate_microenterprise": 0.095,
                "rate_small_business": 0.08,
                "min_amount": 5000,
                "max_amount": 350000,
                "max_term_months": 60,
                "requirements": [
                    "Documento identidad",
                    "Comprobante ingresos",
                    "Avalista opcional"
                ]
            }
        }
    
    def calculate_budget(self, categories: List[str], amounts: List[float]) -> Dict:
        """
        Calcula presupuesto detallado por categorías
        
        Args:
            categories: Lista de categorías de gasto
            amounts: Lista de montos en Bs.
        
        Returns:
            Dict con presupuesto total y desglose
        """
        try:
            if len(categories) != len(amounts):
                raise ValueError("Categorías y montos deben tener la misma longitud")
            
            total = sum(amounts)
            breakdown = {cat: amt for cat, amt in zip(categories, amounts)}
            percentages = {cat: (amt/total)*100 for cat, amt in zip(categories, amounts)}
            
            # Identificar mayor gasto
            max_expense_idx = amounts.index(max(amounts))
            largest_expense = {
                "category": categories[max_expense_idx],
                "amount": amounts[max_expense_idx],
                "percentage": percentages[categories[max_expense_idx]]
            }
            
            return {
                "total_investment": round(total, 2),
                "currency": "Bs",
                "breakdown": breakdown,
                "percentages": {k: round(v, 2) for k, v in percentages.items()},
                "largest_expense": largest_expense,
                "recommendation": self._budget_recommendation(breakdown, total)
            }
        
        except Exception as e:
            logger.error(f"Error calculando presupuesto: {str(e)}")
            return {"error": str(e)}
    
    def _budget_recommendation(self, breakdown: Dict, total: float) -> str:
        """Genera recomendación basada en presupuesto"""
        recommendations = []
        
        # Verificar si alquiler es muy alto (>30% del presupuesto)
        if "alquiler" in breakdown:
            alquiler_pct = (breakdown["alquiler"] / total) * 100
            if alquiler_pct > 30:
                recommendations.append(
                    f"⚠️ Alquiler representa {alquiler_pct:.1f}% del presupuesto (idealmente <30%)"
                )
        
        # Verificar stock inicial
        if "stock" in breakdown or "stock_inicial" in breakdown:
            stock = breakdown.get("stock", breakdown.get("stock_inicial", 0))
            if stock < total * 0.15:
                recommendations.append(
                    "💡 Considera aumentar stock inicial (mínimo 15-20% del presupuesto)"
                )
        
        if not recommendations:
            recommendations.append("✅ Distribución de presupuesto balanceada")
        
        return " | ".join(recommendations)
    
    def simulate_loan(self, monto: float, plazo_meses: int, banco: str) -> Dict:
        """
        Simula préstamo con tasas bolivianas
        
        Args:
            monto: Monto del préstamo en Bs.
            plazo_meses: Plazo en meses
            banco: Banco (FIE, Prodem, Union)
        
        Returns:
            Dict con simulación del préstamo
        """
        try:
            banco_upper = banco.upper()
            if banco_upper not in self.microcredit_data:
                raise ValueError(f"Banco {banco} no disponible")
            
            banco_info = self.microcredit_data[banco_upper]
            
            # Validar montos
            if monto < banco_info["min_amount"]:
                return {
                    "error": f"Monto mínimo: Bs. {banco_info['min_amount']:,.0f}"
                }
            
            if monto > banco_info["max_amount"]:
                return {
                    "error": f"Monto máximo: Bs. {banco_info['max_amount']:,.0f}"
                }
            
            if plazo_meses > banco_info["max_term_months"]:
                return {
                    "error": f"Plazo máximo: {banco_info['max_term_months']} meses"
                }
            
            # Determinar tasa (microempresa por defecto)
            tasa_anual = banco_info["rate_microenterprise"]
            tasa_mensual = tasa_anual / 12
            
            # Calcular cuota mensual (fórmula francesa)
            cuota_mensual = monto * tasa_mensual * (1 + tasa_mensual)**plazo_meses / \
                          ((1 + tasa_mensual)**plazo_meses - 1)
            
            total_pagar = cuota_mensual * plazo_meses
            total_interes = total_pagar - monto
            
            # Calcular capacidad de pago requerida (cuota no debe exceder 30% ingresos)
            ingreso_mensual_requerido = cuota_mensual / 0.30
            
            return {
                "banco": banco_info["name"],
                "monto_solicitado": round(monto, 2),
                "tasa_anual": f"{tasa_anual*100}%",
                "tasa_mensual": f"{tasa_mensual*100:.3f}%",
                "plazo_meses": plazo_meses,
                "cuota_mensual": round(cuota_mensual, 2),
                "total_interes": round(total_interes, 2),
                "total_a_pagar": round(total_pagar, 2),
                "ingreso_mensual_requerido": round(ingreso_mensual_requerido, 2),
                "requisitos": banco_info["requirements"],
                "viabilidad": "VIABLE" if ingreso_mensual_requerido < 15000 else "REVISAR"
            }
        
        except Exception as e:
            logger.error(f"Error simulando préstamo: {str(e)}")
            return {"error": str(e)}
    
    def calculate_taxes(self, monthly_sales: float, monthly_costs: float, 
                       business_type: str) -> Dict:
        """
        Calcula impuestos según estructura legal
        
        Args:
            monthly_sales: Ventas mensuales en Bs.
            monthly_costs: Costos mensuales en Bs.
            business_type: Tipo de empresa (Individual, S.R.L., S.A.)
        
        Returns:
            Dict con desglose de impuestos
        """
        try:
            # IVA (13% sobre ventas)
            iva_monthly = monthly_sales * self.tax_rates["IVA"]
            
            # IT (3% sobre ventas)
            it_monthly = monthly_sales * self.tax_rates["IT"]
            
            # IUE (25% sobre utilidad anual)
            monthly_profit = monthly_sales - monthly_costs
            annual_profit = monthly_profit * 12
            iue_annual = annual_profit * self.tax_rates["IUE"] if annual_profit > 0 else 0
            
            # Total mensual (IVA + IT)
            total_monthly = iva_monthly + it_monthly
            
            # Tasa efectiva mensual
            effective_rate = (total_monthly / monthly_sales * 100) if monthly_sales > 0 else 0
            
            return {
                "monthly_taxes": {
                    "IVA": round(iva_monthly, 2),
                    "IT": round(it_monthly, 2),
                    "total": round(total_monthly, 2)
                },
                "annual_taxes": {
                    "IUE": round(iue_annual, 2)
                },
                "effective_tax_rate": round(effective_rate, 2),
                "business_type": business_type,
                "profit_after_taxes": round(monthly_profit - total_monthly, 2),
                "recommendations": self._tax_recommendations(business_type, monthly_profit)
            }
        
        except Exception as e:
            logger.error(f"Error calculando impuestos: {str(e)}")
            return {"error": str(e)}
    
    def _tax_recommendations(self, business_type: str, profit: float) -> List[str]:
        """Genera recomendaciones fiscales"""
        recs = []
        
        if business_type == "Individual" and profit > 10000:
            recs.append(
                "💡 Con utilidades >Bs.10,000/mes, considera formalizar como S.R.L. para beneficios fiscales"
            )
        
        recs.append(
            "📅 Recuerda: IVA e IT se declaran mensualmente según terminación de NIT"
        )
        
        recs.append(
            "💰 IUE se paga anualmente en enero del siguiente año"
        )
        
        return recs
    
    def break_even_analysis(self, fixed_costs: float, variable_cost_per_unit: float,
                           price_per_unit: float) -> Dict:
        """
        Análisis de punto de equilibrio
        
        Args:
            fixed_costs: Costos fijos mensuales
            variable_cost_per_unit: Costo variable por unidad
            price_per_unit: Precio de venta por unidad
        
        Returns:
            Dict con análisis de punto de equilibrio
        """
        try:
            contribution_margin = price_per_unit - variable_cost_per_unit
            
            if contribution_margin <= 0:
                return {
                    "error": "Precio de venta debe ser mayor al costo variable"
                }
            
            # Unidades necesarias para cubrir costos
            break_even_units = fixed_costs / contribution_margin
            
            # Ingresos en punto de equilibrio
            break_even_revenue = break_even_units * price_per_unit
            
            # Margen de contribución %
            contribution_margin_pct = (contribution_margin / price_per_unit) * 100
            
            return {
                "break_even_units": round(break_even_units, 2),
                "break_even_revenue": round(break_even_revenue, 2),
                "contribution_margin": round(contribution_margin, 2),
                "contribution_margin_percentage": round(contribution_margin_pct, 2),
                "recommendation": f"Necesitas vender {round(break_even_units)} unidades/mes para cubrir costos"
            }
        
        except Exception as e:
            logger.error(f"Error en análisis break-even: {str(e)}")
            return {"error": str(e)}
    
    def recommend_legal_structure(self, business_type: str, initial_capital: float,
                                  num_partners: int = 1) -> Dict:
        """
        Recomienda estructura legal según características del negocio
        
        Args:
            business_type: Tipo de negocio
            initial_capital: Capital inicial
            num_partners: Número de socios
        
        Returns:
            Dict con recomendación de estructura legal
        """
        try:
            recommendations = []
            
            # Empresa Individual
            if num_partners == 1 and initial_capital < 20000:
                recommendations.append({
                    "structure": "Empresa Individual",
                    "score": 85,
                    "pros": [
                        "Trámite más simple y económico (Bs. 1,500-1,900)",
                        "Rápido de constituir (15-20 días)",
                        "Ideal para iniciar"
                    ],
                    "cons": [
                        "Responsabilidad ilimitada",
                        "Dificulta acceso a créditos grandes",
                        "Patrimonio personal en riesgo"
                    ],
                    "cost": 1700,
                    "time_days": 20
                })
            
            # S.R.L. (Recomendada para mayoría)
            if initial_capital >= 10000 or num_partners > 1:
                recommendations.append({
                    "structure": "S.R.L. (Sociedad de Responsabilidad Limitada)",
                    "score": 95,
                    "pros": [
                        "Responsabilidad limitada al capital aportado",
                        "Mejor acceso a microcréditos",
                        "Profesionaliza el negocio",
                        "Hasta 25 socios permitidos"
                    ],
                    "cons": [
                        "Trámite más costoso (Bs. 2,000-3,200)",
                        "Tiempo de constitución: 30-45 días",
                        "Requiere libros contables"
                    ],
                    "cost": 2500,
                    "time_days": 35
                })
            
            # S.A. (Solo para grandes inversiones)
            if initial_capital >= 100000:
                recommendations.append({
                    "structure": "S.A. (Sociedad Anónima)",
                    "score": 70,
                    "pros": [
                        "Acceso a inversores",
                        "Emisión de acciones",
                        "Credibilidad empresarial"
                    ],
                    "cons": [
                        "Trámite complejo y costoso (Bs. 4,000+)",
                        "Requiere auditoría externa",
                        "Mayor control fiscal"
                    ],
                    "cost": 4500,
                    "time_days": 60
                })
            
            # Ordenar por score
            recommendations.sort(key=lambda x: x["score"], reverse=True)
            
            return {
                "recommended": recommendations[0]["structure"] if recommendations else "S.R.L.",
                "all_options": recommendations,
                "business_type": business_type,
                "initial_capital": initial_capital,
                "num_partners": num_partners
            }
        
        except Exception as e:
            logger.error(f"Error recomendando estructura legal: {str(e)}")
            return {"error": str(e)}


