"""
Regulatory Tools - Herramientas del Agente Regulatorio
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta

from config import logger


class RegulatoryTools:
    """Herramientas para cumplimiento regulatorio en Bolivia"""
    
    def __init__(self):
        self.formalization_steps = self._load_formalization_steps()
        self.tax_calendar = self._load_tax_calendar()
    
    def _load_formalization_steps(self) -> List[Dict]:
        """Pasos para formalización en Bolivia"""
        return [
            {
                "step": 1,
                "name": "Decidir Tipo Societario",
                "description": "Elegir entre Empresa Individual, S.R.L., S.A., Cooperativa",
                "duration_days": 2,
                "cost_min": 0,
                "cost_max": 0,
                "requirements": ["Análisis del negocio", "Capital inicial definido"],
                "outcome": "Decisión de estructura legal"
            },
            {
                "step": 2,
                "name": "Elaborar Minuta Constitutiva",
                "description": "Redacción del documento constitutivo con abogado",
                "duration_days": 7,
                "cost_min": 200,
                "cost_max": 400,
                "requirements": ["Abogado", "Datos de socios", "Objeto social definido"],
                "outcome": "Minuta lista para protocolización"
            },
            {
                "step": 3,
                "name": "Protocolización Notarial",
                "description": "Elevar minuta a escritura pública ante notario",
                "duration_days": 3,
                "cost_min": 300,
                "cost_max": 600,
                "requirements": ["Minuta aprobada", "Presencia de socios", "CI vigente"],
                "outcome": "Escritura pública"
            },
            {
                "step": 4,
                "name": "Inscripción en SEPREC",
                "description": "Registro en Servicio Plurinacional de Registro de Comercio",
                "duration_days": 5,
                "cost_min": 150,
                "cost_max": 300,
                "requirements": ["Escritura pública", "Formularios SEPREC"],
                "outcome": "Matrícula de Comercio"
            },
            {
                "step": 5,
                "name": "Obtención de NIT",
                "description": "Número de Identificación Tributaria en SIN",
                "duration_days": 3,
                "cost_min": 0,
                "cost_max": 0,
                "requirements": ["Matrícula de Comercio", "CI de representante legal"],
                "outcome": "NIT activo"
            },
            {
                "step": 6,
                "name": "Registro en ROE",
                "description": "Registro Obligatorio de Empleadores (Ministerio de Trabajo)",
                "duration_days": 3,
                "cost_min": 100,
                "cost_max": 300,
                "requirements": ["NIT", "Matrícula de Comercio"],
                "outcome": "Código de empleador"
            },
            {
                "step": 7,
                "name": "Licencia Municipal",
                "description": "Permiso de funcionamiento del municipio",
                "duration_days": 10,
                "cost_min": 500,
                "cost_max": 2000,
                "requirements": ["NIT", "Uso de suelo aprobado", "Inspección sanitaria si aplica"],
                "outcome": "Licencia de funcionamiento"
            },
            {
                "step": 8,
                "name": "Registros Específicos",
                "description": "Según actividad (SENASAG para alimentos, etc.)",
                "duration_days": 5,
                "cost_min": 0,
                "cost_max": 500,
                "requirements": ["Variable según sector"],
                "outcome": "Permisos específicos"
            },
            {
                "step": 9,
                "name": "Registro de Marca (Opcional)",
                "description": "Protección de propiedad intelectual",
                "duration_days": 30,
                "cost_min": 200,
                "cost_max": 500,
                "requirements": ["Búsqueda de antecedentes", "Logotipo/nombre"],
                "outcome": "Marca registrada (10 años)"
            }
        ]
    
    def _load_tax_calendar(self) -> Dict:
        """Calendario tributario Bolivia"""
        return {
            "IVA": {
                "rate": 0.13,
                "frequency": "monthly",
                "forms": ["200", "210"],
                "filing_rule": "Según último dígito NIT",
                "digits_schedule": {
                    "1": "días 1-5",
                    "2": "días 6-10",
                    "3": "días 11-15",
                    "4": "días 16-20",
                    "5": "días 21-25",
                    "6": "días 26-30",
                    "7": "días 1-5 mes siguiente",
                    "8": "días 6-10 mes siguiente",
                    "9": "días 11-15 mes siguiente",
                    "0": "días 16-20 mes siguiente"
                }
            },
            "IT": {
                "rate": 0.03,
                "frequency": "monthly",
                "forms": ["400"],
                "filing_rule": "Mismo cronograma que IVA"
            },
            "IUE": {
                "rate": 0.25,
                "frequency": "annual",
                "forms": ["500"],
                "filing_month": "Enero del año siguiente",
                "compensation": "25% del IT pagado anualmente"
            },
            "RC-IVA": {
                "rate": 0.13,
                "frequency": "monthly",
                "forms": ["604"],
                "applies_to": "Agentes de retención"
            }
        }
    
    def get_formalization_steps(self, business_type: str) -> Dict:
        """
        Obtiene pasos de formalización según tipo de negocio
        
        Args:
            business_type: Tipo de empresa (Individual, S.R.L., S.A.)
        
        Returns:
            Dict con pasos detallados
        """
        try:
            # Filtrar pasos según tipo
            all_steps = self.formalization_steps.copy()
            
            # Empresa Individual no necesita socios múltiples
            if business_type.upper() == "INDIVIDUAL":
                all_steps[1]["description"] = "Redacción simplificada para empresa individual"
                all_steps[1]["cost_min"] = 150
                all_steps[1]["cost_max"] = 300
            
            # S.R.L. es el estándar (sin cambios)
            
            # S.A. requiere más requisitos
            if business_type.upper() == "S.A.":
                all_steps[1]["cost_min"] = 400
                all_steps[1]["cost_max"] = 800
                all_steps[2]["cost_min"] = 600
                all_steps[2]["cost_max"] = 1000
            
            # Calcular totales
            total_days = sum(step["duration_days"] for step in all_steps)
            total_cost_min = sum(step["cost_min"] for step in all_steps)
            total_cost_max = sum(step["cost_max"] for step in all_steps)
            
            return {
                "business_type": business_type,
                "total_steps": len(all_steps),
                "estimated_duration_days": total_days,
                "estimated_cost": {
                    "min": total_cost_min,
                    "max": total_cost_max,
                    "average": round((total_cost_min + total_cost_max) / 2, 2)
                },
                "steps": all_steps,
                "recommendation": self._formalization_recommendation(business_type),
                "important_notes": [
                    "⏰ Proceso total: 30-60 días aproximadamente",
                    "💰 Presupuesto necesario: Bs. {}-{}".format(total_cost_min, total_cost_max),
                    "📋 Mantén copias de todos los documentos",
                    "🤝 Considera contratar gestor para agilizar trámites"
                ]
            }
        
        except Exception as e:
            logger.error(f"Error obteniendo pasos de formalización: {str(e)}")
            return {"error": str(e)}
    
    def _formalization_recommendation(self, business_type: str) -> str:
        """Genera recomendación de formalización"""
        if business_type.upper() == "INDIVIDUAL":
            return "✅ Proceso más rápido y económico. Ideal para empezar rápido."
        elif business_type.upper() == "S.R.L.":
            return "✅ RECOMENDADO: Balance entre costo y beneficios. Mejor para acceder a créditos."
        elif business_type.upper() == "S.A.":
            return "⚠️ Proceso más largo y costoso. Solo si planeas crecer significativamente."
        else:
            return "Consulta con un abogado para casos especiales."
    
    def calculate_registration_costs(self, structure: str, city: str = "Santa Cruz") -> Dict:
        """
        Calcula costos de registro detallados
        
        Args:
            structure: Estructura legal
            city: Ciudad (puede variar costos municipales)
        
        Returns:
            Dict con desglose de costos
        """
        try:
            base_costs = {
                "INDIVIDUAL": {
                    "minuta": 300,
                    "notaria": 400,
                    "seprec": 200,
                    "nit": 0,
                    "roe": 100,
                    "municipal": 800
                },
                "S.R.L.": {
                    "minuta": 350,
                    "notaria": 500,
                    "seprec": 250,
                    "nit": 0,
                    "roe": 150,
                    "municipal": 1000
                },
                "S.A.": {
                    "minuta": 600,
                    "notaria": 800,
                    "seprec": 400,
                    "nit": 0,
                    "roe": 200,
                    "municipal": 1500
                }
            }
            
            structure_upper = structure.upper()
            if structure_upper not in base_costs:
                structure_upper = "S.R.L."  # Default
            
            costs = base_costs[structure_upper]
            
            # Ajuste por ciudad (La Paz suele ser más caro)
            city_multiplier = 1.2 if city == "La Paz" else 1.0
            
            adjusted_costs = {k: v * city_multiplier for k, v in costs.items()}
            total = sum(adjusted_costs.values())
            
            return {
                "structure": structure,
                "city": city,
                "breakdown": {k: round(v, 2) for k, v in adjusted_costs.items()},
                "subtotal": round(total, 2),
                "contingency_10pct": round(total * 0.10, 2),
                "total_estimated": round(total * 1.10, 2),
                "payment_schedule": [
                    {"stage": "Inicio (Minuta + Notaría)", "amount": round((adjusted_costs["minuta"] + adjusted_costs["notaria"]), 2)},
                    {"stage": "Registro (SEPREC)", "amount": round(adjusted_costs["seprec"], 2)},
                    {"stage": "Finalización (ROE + Municipal)", "amount": round((adjusted_costs["roe"] + adjusted_costs["municipal"]), 2)}
                ],
                "recommendation": "💡 Reserva 10% adicional para imprevistos"
            }
        
        except Exception as e:
            logger.error(f"Error calculando costos de registro: {str(e)}")
            return {"error": str(e)}
    
    def get_compliance_calendar(self, year: int, nit_last_digit: Optional[int] = None) -> Dict:
        """
        Genera calendario de cumplimiento tributario
        
        Args:
            year: Año del calendario
            nit_last_digit: Último dígito del NIT para calcular fechas exactas
        
        Returns:
            Dict con calendario tributario
        """
        try:
            calendar = {
                "year": year,
                "monthly_obligations": [],
                "annual_obligations": []
            }
            
            # IVA e IT mensual
            for month in range(1, 13):
                month_name = datetime(year, month, 1).strftime("%B")
                
                # Calcular ventana de presentación
                if nit_last_digit is not None:
                    filing_window = self._calculate_filing_window(nit_last_digit, year, month)
                else:
                    filing_window = "Según último dígito NIT"
                
                calendar["monthly_obligations"].append({
                    "month": month_name,
                    "obligations": [
                        {
                            "tax": "IVA",
                            "form": "200/210",
                            "rate": "13%",
                            "filing_window": filing_window
                        },
                        {
                            "tax": "IT",
                            "form": "400",
                            "rate": "3%",
                            "filing_window": filing_window
                        }
                    ]
                })
            
            # IUE anual
            calendar["annual_obligations"].append({
                "tax": "IUE",
                "form": "500",
                "rate": "25%",
                "filing_month": "Enero",
                "filing_year": year + 1,
                "description": "Impuesto sobre utilidades del año {}".format(year)
            })
            
            # Fechas críticas
            calendar["critical_dates"] = self._get_critical_dates(year, nit_last_digit)
            
            return calendar
        
        except Exception as e:
            logger.error(f"Error generando calendario: {str(e)}")
            return {"error": str(e)}
    
    def _calculate_filing_window(self, nit_digit: int, year: int, month: int) -> str:
        """Calcula ventana de presentación según NIT"""
        schedules = {
            1: "días 1-5",
            2: "días 6-10",
            3: "días 11-15",
            4: "días 16-20",
            5: "días 21-25",
            6: "días 26-30",
            7: "días 1-5 (mes siguiente)",
            8: "días 6-10 (mes siguiente)",
            9: "días 11-15 (mes siguiente)",
            0: "días 16-20 (mes siguiente)"
        }
        
        return schedules.get(nit_digit, "Consultar SIN")
    
    def _get_critical_dates(self, year: int, nit_digit: Optional[int]) -> List[Dict]:
        """Identifica fechas críticas del año"""
        critical = []
        
        # IUE del año anterior
        critical.append({
            "date": f"{year}-01-31",
            "description": "Fecha límite IUE año {}".format(year-1),
            "priority": "ALTA"
        })
        
        # Renovación licencia municipal
        critical.append({
            "date": f"{year}-03-31",
            "description": "Renovación típica de licencia municipal",
            "priority": "MEDIA"
        })
        
        return critical
    
    def get_regulatory_requirements(self, activity: str) -> Dict:
        """
        Obtiene requisitos regulatorios según actividad económica
        
        Args:
            activity: Actividad económica
        
        Returns:
            Dict con requisitos específicos
        """
        try:
            activity_lower = activity.lower()
            
            requirements = {
                "basic": [
                    "NIT activo",
                    "Matrícula de Comercio",
                    "Licencia Municipal"
                ],
                "specific": [],
                "optional": []
            }
            
            # Requisitos específicos por sector
            if "restaurante" in activity_lower or "comida" in activity_lower or "gastronomía" in activity_lower:
                requirements["specific"].extend([
                    "Registro SENASAG (Servicio Nacional de Sanidad Agropecuaria)",
                    "Carnet sanitario del personal",
                    "Certificado de fumigación",
                    "Manipulación de alimentos (capacitación)"
                ])
                requirements["optional"].append("Certificación BPM (Buenas Prácticas de Manufactura)")
            
            elif "salud" in activity_lower or "clínica" in activity_lower:
                requirements["specific"].extend([
                    "Registro en SEDES (Servicio Departamental de Salud)",
                    "Profesionales con registro CONAREME",
                    "Protocolos de bioseguridad"
                ])
            
            elif "educación" in activity_lower or "colegio" in activity_lower:
                requirements["specific"].extend([
                    "Registro en Ministerio de Educación",
                    "Infraestructura aprobada",
                    "Personal docente certificado"
                ])
            
            elif "transporte" in activity_lower:
                requirements["specific"].extend([
                    "Registro en ATT (Autoridad de Transporte)",
                    "Vehículos con RUAT al día",
                    "SOAT vigente"
                ])
            
            else:
                requirements["specific"].append("Consultar FUNDEMPRESA para requisitos específicos")
            
            return {
                "activity": activity,
                "requirements": requirements,
                "processing_time": "15-30 días para permisos específicos",
                "recommendation": "Inicia trámites de permisos específicos DESPUÉS de tener NIT"
            }
        
        except Exception as e:
            logger.error(f"Error obteniendo requisitos: {str(e)}")
            return {"error": str(e)}
    
    def validate_regulatory_compliance(self, enterprise_data: Dict) -> Dict:
        """
        Valida cumplimiento regulatorio de una empresa
        
        Args:
            enterprise_data: Datos de la empresa
        
        Returns:
            Dict con estado de cumplimiento
        """
        try:
            compliance_status = {
                "overall_status": "COMPLETO",
                "score": 100,
                "checks": [],
                "warnings": [],
                "critical_missing": []
            }
            
            # Check: NIT
            if not enterprise_data.get("nit"):
                compliance_status["critical_missing"].append("NIT no registrado")
                compliance_status["score"] -= 30
            else:
                compliance_status["checks"].append("✅ NIT activo")
            
            # Check: Licencia municipal
            if not enterprise_data.get("municipal_license"):
                compliance_status["warnings"].append("Licencia municipal no verificada")
                compliance_status["score"] -= 20
            else:
                compliance_status["checks"].append("✅ Licencia municipal vigente")
            
            # Check: Estructura legal
            if not enterprise_data.get("legal_structure"):
                compliance_status["warnings"].append("Estructura legal no definida")
                compliance_status["score"] -= 15
            else:
                compliance_status["checks"].append(f"✅ Estructura: {enterprise_data['legal_structure']}")
            
            # Determinar estado global
            if compliance_status["score"] < 50:
                compliance_status["overall_status"] = "CRÍTICO"
            elif compliance_status["score"] < 70:
                compliance_status["overall_status"] = "REQUIERE ATENCIÓN"
            elif compliance_status["score"] < 90:
                compliance_status["overall_status"] = "PARCIAL"
            else:
                compliance_status["overall_status"] = "COMPLETO"
            
            return compliance_status
        
        except Exception as e:
            logger.error(f"Error validando cumplimiento: {str(e)}")
            return {"error": str(e)}


