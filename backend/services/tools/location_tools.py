"""
Location Tools - Herramientas del Agente de Ubicación y Red
"""
from typing import Dict, List, Optional
from datetime import datetime

from config import logger


class LocationTools:
    """Herramientas para análisis de ubicación y networking"""
    
    def __init__(self):
        self.commercial_zones = self._load_commercial_zones()
        self.fairs = self._load_fairs_calendar()
        self.microfinance = self._load_microfinance_institutions()
    
    def _load_commercial_zones(self) -> Dict:
        """Zonas comerciales por ciudad"""
        return {
            "Santa Cruz": [
                {
                    "name": "Centro (Casco Viejo)",
                    "rent_min": 1500,
                    "rent_max": 2500,
                    "currency": "USD",
                    "foot_traffic": "muy_alto",
                    "competition": "muy_alta",
                    "description": "Comercio consolidado, peatonal 24/7"
                },
                {
                    "name": "Zona Sur (3er Anillo)",
                    "rent_min": 600,
                    "rent_max": 1200,
                    "currency": "USD",
                    "foot_traffic": "medio_alto",
                    "competition": "media",
                    "description": "Equilibrio ideal, clase media accesible"
                },
                {
                    "name": "Urubó",
                    "rent_min": 2000,
                    "rent_max": 3000,
                    "currency": "USD",
                    "foot_traffic": "bajo_calificado",
                    "competition": "baja",
                    "description": "Premium, malls modernos, clase alta"
                }
            ],
            "La Paz": [
                {
                    "name": "Zona Sur",
                    "rent_min": 600,
                    "rent_max": 1200,
                    "currency": "USD",
                    "foot_traffic": "medio",
                    "competition": "media",
                    "description": "Clase alta, servicios profesionales"
                },
                {
                    "name": "Centro",
                    "rent_min": 200,
                    "rent_max": 500,
                    "currency": "USD",
                    "foot_traffic": "muy_alto",
                    "competition": "muy_alta",
                    "description": "Comercio tradicional, informal alto"
                }
            ],
            "Cochabamba": [
                {
                    "name": "Centro Histórico",
                    "rent_min": 300,
                    "rent_max": 800,
                    "currency": "USD",
                    "foot_traffic": "alto",
                    "competition": "media",
                    "description": "Gastronomía y artesanía fuerte"
                }
            ]
        }
    
    def _load_fairs_calendar(self) -> List[Dict]:
        """Calendario de ferias 2025-2026"""
        return [
            {
                "name": "FIPAZ",
                "location": "La Paz",
                "date_start": "2025-10-29",
                "date_end": "2025-11-09",
                "days": 12,
                "type": "Multisectorial",
                "expected_visitors": 50000,
                "booth_cost_min": 5000,
                "booth_cost_max": 20000
            },
            {
                "name": "EXPOCRUZ",
                "location": "Santa Cruz",
                "date_start": "2026-09-18",
                "date_end": "2026-09-27",
                "days": 10,
                "type": "Multisectorial (La más grande)",
                "expected_visitors": 100000,
                "booth_cost_min": 10000,
                "booth_cost_max": 50000
            },
            {
                "name": "FICAD",
                "location": "Santa Cruz",
                "date_start": "2026-03-25",
                "date_end": "2026-03-29",
                "days": 5,
                "type": "Construcción y Diseño",
                "expected_visitors": 30000,
                "booth_cost_min": 8000,
                "booth_cost_max": 25000
            },
            {
                "name": "Agropecruz",
                "location": "Santa Cruz",
                "date_start": "2026-04-15",
                "date_end": "2026-04-19",
                "days": 5,
                "type": "Agroalimentario",
                "expected_visitors": 40000,
                "booth_cost_min": 7000,
                "booth_cost_max": 20000
            }
        ]
    
    def _load_microfinance_institutions(self) -> List[Dict]:
        """Instituciones microfinancieras"""
        return [
            {
                "name": "Banco FIE",
                "type": "Banco",
                "focus": "Rural y microempresa",
                "min_amount": 5000,
                "rate": 11.5,
                "approval_days": 10,
                "presence": "Nacional"
            },
            {
                "name": "Banco Prodem",
                "type": "Banco",
                "focus": "Pequeña empresa formal",
                "min_amount": 10000,
                "rate": 10.0,
                "approval_days": 15,
                "presence": "Nacional"
            },
            {
                "name": "Banco Unión",
                "type": "Banco",
                "focus": "General",
                "min_amount": 5000,
                "rate": 9.5,
                "approval_days": 12,
                "presence": "Nacional"
            }
        ]
    
    def find_commercial_zones(self, budget: float, business_type: str, city: str) -> Dict:
        """
        Encuentra zonas comerciales según presupuesto
        
        Args:
            budget: Presupuesto mensual para alquiler (USD)
            business_type: Tipo de negocio
            city: Ciudad
        
        Returns:
            Dict con zonas recomendadas
        """
        try:
            city_title = city.title()
            
            if city_title not in self.commercial_zones:
                available = list(self.commercial_zones.keys())
                return {
                    "error": f"Ciudad no disponible. Ciudades: {', '.join(available)}"
                }
            
            zones = self.commercial_zones[city_title]
            
            # Filtrar por presupuesto
            affordable_zones = [
                z for z in zones
                if z["rent_min"] <= budget <= z["rent_max"] * 1.2  # 20% flexibilidad
            ]
            
            if not affordable_zones:
                # Sugerir zonas cercanas al presupuesto
                all_zones_sorted = sorted(zones, key=lambda x: abs((x["rent_min"] + x["rent_max"])/2 - budget))
                return {
                    "city": city,
                    "budget": budget,
                    "zones_in_budget": [],
                    "nearest_options": all_zones_sorted[:2],
                    "recommendation": f"💡 Con presupuesto de ${budget}, considera ajustar a ${all_zones_sorted[0]['rent_min']}-${all_zones_sorted[0]['rent_max']}"
                }
            
            # Rankear zonas
            ranked_zones = self._rank_zones(affordable_zones, business_type, budget)
            
            return {
                "city": city,
                "business_type": business_type,
                "budget": budget,
                "zones_found": len(ranked_zones),
                "recommended_zones": ranked_zones,
                "top_choice": ranked_zones[0] if ranked_zones else None
            }
        
        except Exception as e:
            logger.error(f"Error buscando zonas: {str(e)}")
            return {"error": str(e)}
    
    def _rank_zones(self, zones: List[Dict], business_type: str, budget: float) -> List[Dict]:
        """Rankea zonas según idoneidad"""
        ranked = []
        
        for zone in zones:
            score = 100
            
            # Penalizar por competencia si es negocio nuevo
            if zone["competition"] == "muy_alta":
                score -= 20
            elif zone["competition"] == "alta":
                score -= 10
            
            # Premiar flujo peatonal
            if zone["foot_traffic"] == "muy_alto":
                score += 15
            elif zone["foot_traffic"] == "medio_alto":
                score += 10
            
            # Ajustar por presupuesto (mejor si está en rango cómodo)
            avg_rent = (zone["rent_min"] + zone["rent_max"]) / 2
            if budget >= avg_rent * 1.3:  # Mucho margen
                score += 10
            
            ranked.append({
                **zone,
                "score": score,
                "viability": "EXCELENTE" if score >= 90 else "BUENA" if score >= 70 else "ACEPTABLE"
            })
        
        return sorted(ranked, key=lambda x: x["score"], reverse=True)
    
    def get_event_calendar(self, month: Optional[int] = None, event_type: Optional[str] = None,
                          city: Optional[str] = None) -> Dict:
        """
        Obtiene calendario de ferias y eventos
        
        Args:
            month: Mes (1-12)
            event_type: Tipo de evento
            city: Ciudad
        
        Returns:
            Dict con eventos
        """
        try:
            events = self.fairs.copy()
            
            # Filtrar por mes
            if month:
                events = [
                    e for e in events
                    if datetime.fromisoformat(e["date_start"]).month == month
                ]
            
            # Filtrar por ciudad
            if city:
                events = [e for e in events if city.lower() in e["location"].lower()]
            
            # Filtrar por tipo
            if event_type:
                events = [e for e in events if event_type.lower() in e["type"].lower()]
            
            # Calcular días restantes
            for event in events:
                start_date = datetime.fromisoformat(event["date_start"])
                days_until = (start_date - datetime.now()).days
                event["days_until"] = days_until
                event["status"] = "PRÓXIMO" if days_until > 0 else "PASADO"
            
            # Ordenar por fecha
            events.sort(key=lambda x: x["date_start"])
            
            return {
                "total_events": len(events),
                "events": events,
                "recommendation": self._event_recommendation(events)
            }
        
        except Exception as e:
            logger.error(f"Error obteniendo calendario: {str(e)}")
            return {"error": str(e)}
    
    def _event_recommendation(self, events: List[Dict]) -> str:
        """Genera recomendación de eventos"""
        upcoming = [e for e in events if e.get("days_until", -1) > 0]
        
        if not upcoming:
            return "No hay eventos próximos programados"
        
        next_event = upcoming[0]
        return f"📅 Próximo: {next_event['name']} en {next_event['days_until']} días ({next_event['location']})"
    
    def find_microfinance_options(self, amount: float, term_months: int,
                                  sector: Optional[str] = None) -> Dict:
        """
        Encuentra opciones de microfinancieras
        
        Args:
            amount: Monto requerido
            term_months: Plazo en meses
            sector: Sector del negocio
        
        Returns:
            Dict con opciones disponibles
        """
        try:
            institutions = self.microfinance.copy()
            
            # Filtrar por monto mínimo
            suitable = [
                inst for inst in institutions
                if inst["min_amount"] <= amount
            ]
            
            if not suitable:
                return {
                    "error": f"Monto mínimo requerido: Bs. {min(i['min_amount'] for i in institutions)}"
                }
            
            # Calcular cuota mensual para cada uno
            for inst in suitable:
                rate_monthly = inst["rate"] / 100 / 12
                payment = amount * rate_monthly * (1 + rate_monthly)**term_months / \
                         ((1 + rate_monthly)**term_months - 1)
                inst["monthly_payment"] = round(payment, 2)
                inst["total_to_pay"] = round(payment * term_months, 2)
                inst["total_interest"] = round((payment * term_months) - amount, 2)
            
            # Ordenar por tasa (mejor primero)
            suitable.sort(key=lambda x: x["rate"])
            
            return {
                "amount_requested": amount,
                "term_months": term_months,
                "options_found": len(suitable),
                "institutions": suitable,
                "best_rate": suitable[0] if suitable else None,
                "recommendation": f"💡 Mejor tasa: {suitable[0]['name']} ({suitable[0]['rate']}%)" if suitable else "No hay opciones disponibles"
            }
        
        except Exception as e:
            logger.error(f"Error buscando microfinancieras: {str(e)}")
            return {"error": str(e)}


