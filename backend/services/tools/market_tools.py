"""
Market Tools - Herramientas del Agente de Mercado
"""
from typing import Dict, List, Optional
import json
from pathlib import Path
from datetime import datetime, timedelta

from config import logger


class MarketTools:
    """Herramientas para análisis de mercado en Bolivia"""
    
    def __init__(self):
        # Cargar datos de precios
        self.prices_data = self._load_prices_data()
    
    def _load_prices_data(self) -> Dict:
        """Cargar datos de precios históricos"""
        try:
            data_path = Path("data/bolivia_prices.json")
            if data_path.exists():
                with open(data_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            else:
                logger.warning("Archivo de precios no encontrado, usando datos por defecto")
                return self._default_prices_data()
        except Exception as e:
            logger.error(f"Error cargando datos de precios: {str(e)}")
            return self._default_prices_data()
    
    def _default_prices_data(self) -> Dict:
        """Datos por defecto de precios (Enero 2025)"""
        return {
            "La Paz": {
                "pan_integral_500g": {
                    "current": 9.48,
                    "unit": "Bs",
                    "history_30d": [9.50, 9.45, 9.48, 9.50, 9.48],
                    "trend": "stable"
                },
                "leche_fresca_1l": {
                    "current": 7.57,
                    "unit": "Bs",
                    "history_30d": [7.60, 7.55, 7.57, 7.58, 7.57],
                    "trend": "stable"
                },
                "carne_roja_kg": {
                    "current": 43.73,
                    "unit": "Bs",
                    "history_30d": [43.00, 43.50, 43.70, 43.75, 43.73],
                    "trend": "increasing"
                },
                "tomate_lb": {
                    "current": 3.64,
                    "unit": "Bs",
                    "history_30d": [4.00, 3.80, 3.70, 3.65, 3.64],
                    "trend": "decreasing"
                },
                "restaurant_meal_economic": {
                    "current": 20.00,
                    "unit": "Bs",
                    "history_30d": [20.00] * 5,
                    "trend": "stable"
                },
                "restaurant_meal_medium": {
                    "current": 200.00,
                    "unit": "Bs/pareja",
                    "history_30d": [200.00] * 5,
                    "trend": "stable"
                }
            },
            "Santa Cruz": {
                "pan_integral_500g": {
                    "current": 9.20,
                    "unit": "Bs",
                    "history_30d": [9.25, 9.20, 9.20, 9.22, 9.20],
                    "trend": "stable"
                },
                "carne_roja_kg": {
                    "current": 42.50,
                    "unit": "Bs",
                    "history_30d": [42.00, 42.30, 42.50, 42.55, 42.50],
                    "trend": "increasing"
                },
                "restaurant_meal_economic": {
                    "current": 18.00,
                    "unit": "Bs",
                    "history_30d": [18.00] * 5,
                    "trend": "stable"
                },
                "restaurant_meal_medium": {
                    "current": 180.00,
                    "unit": "Bs/pareja",
                    "history_30d": [180.00] * 5,
                    "trend": "stable"
                }
            },
            "Cochabamba": {
                "pan_integral_500g": {
                    "current": 8.90,
                    "unit": "Bs",
                    "history_30d": [9.00, 8.95, 8.90, 8.92, 8.90],
                    "trend": "decreasing"
                },
                "carne_roja_kg": {
                    "current": 41.00,
                    "unit": "Bs",
                    "history_30d": [40.50, 40.80, 41.00, 41.10, 41.00],
                    "trend": "stable"
                }
            }
        }
    
    def get_product_price(self, product: str, city: str, days_back: int = 30) -> Dict:
        """
        Obtiene precio actual y histórico de un producto
        
        Args:
            product: Nombre del producto
            city: Ciudad en Bolivia
            days_back: Días de histórico (no usado en versión simple)
        
        Returns:
            Dict con información de precios
        """
        try:
            # Normalizar nombres
            city_normalized = city.title()
            product_normalized = product.lower().replace(" ", "_")
            
            if city_normalized not in self.prices_data:
                available_cities = list(self.prices_data.keys())
                return {
                    "error": f"Ciudad no disponible. Ciudades: {', '.join(available_cities)}"
                }
            
            city_data = self.prices_data[city_normalized]
            
            # Buscar producto (fuzzy match)
            matching_product = None
            for prod_key in city_data.keys():
                if product_normalized in prod_key or prod_key in product_normalized:
                    matching_product = prod_key
                    break
            
            if not matching_product:
                available_products = list(city_data.keys())
                return {
                    "error": f"Producto no encontrado. Productos disponibles: {', '.join(available_products)}"
                }
            
            product_data = city_data[matching_product]
            history = product_data.get("history_30d", [])
            
            # Calcular estadísticas
            if history:
                avg_30d = sum(history) / len(history)
                min_30d = min(history)
                max_30d = max(history)
                
                # Calcular cambio porcentual
                if len(history) > 1:
                    change_pct = ((product_data["current"] - history[0]) / history[0]) * 100
                else:
                    change_pct = 0
            else:
                avg_30d = product_data["current"]
                min_30d = product_data["current"]
                max_30d = product_data["current"]
                change_pct = 0
            
            return {
                "product": product,
                "city": city_normalized,
                "current_price": product_data["current"],
                "currency": product_data["unit"],
                "average_30d": round(avg_30d, 2),
                "min_30d": round(min_30d, 2),
                "max_30d": round(max_30d, 2),
                "trend": product_data.get("trend", "stable"),
                "change_percentage": round(change_pct, 2),
                "last_update": datetime.now().strftime("%Y-%m-%d"),
                "volatility": "baja" if abs(change_pct) < 5 else "media" if abs(change_pct) < 15 else "alta"
            }
        
        except Exception as e:
            logger.error(f"Error obteniendo precio: {str(e)}")
            return {"error": str(e)}
    
    def analyze_competition(self, product: str, city: str, radius_km: int = 2) -> Dict:
        """
        Analiza competencia en zona específica
        
        Args:
            product: Producto o servicio
            city: Ciudad
            radius_km: Radio de búsqueda en km
        
        Returns:
            Dict con análisis de competencia
        """
        try:
            # Datos simulados de competidores (en producción, vendría de DB o API)
            competitors = self._generate_mock_competitors(product, city)
            
            if not competitors:
                return {
                    "message": "No se encontraron competidores cercanos",
                    "opportunity": "EXCELENTE - Poca competencia en la zona"
                }
            
            # Calcular estadísticas
            prices = [c["price"] for c in competitors]
            avg_price = sum(prices) / len(prices)
            
            # Análisis de ratings
            ratings = [c.get("rating", 0) for c in competitors]
            avg_rating = sum(ratings) / len(ratings) if ratings else 0
            
            # Recomendación de precio
            recommended_price = self._calculate_recommended_price(avg_price, ratings, prices)
            
            return {
                "product": product,
                "city": city,
                "radius_km": radius_km,
                "competitors_found": len(competitors),
                "competitors": competitors,
                "market_analysis": {
                    "average_price": round(avg_price, 2),
                    "price_range": {
                        "min": min(prices),
                        "max": max(prices)
                    },
                    "average_rating": round(avg_rating, 1),
                    "competition_level": self._assess_competition_level(len(competitors))
                },
                "pricing_recommendation": {
                    "suggested_price": round(recommended_price, 2),
                    "strategy": self._pricing_strategy(avg_price, recommended_price),
                    "reasoning": self._pricing_reasoning(competitors, avg_price)
                }
            }
        
        except Exception as e:
            logger.error(f"Error analizando competencia: {str(e)}")
            return {"error": str(e)}
    
    def _generate_mock_competitors(self, product: str, city: str) -> List[Dict]:
        """Genera datos simulados de competidores"""
        # En producción, esto vendría de una base de datos real
        
        if "restaurante" in product.lower() or "restaurant" in product.lower():
            return [
                {
                    "name": "Restaurante El Buen Sabor",
                    "price": 185,
                    "distance_km": 0.5,
                    "rating": 4.2,
                    "reviews": 45
                },
                {
                    "name": "Comedor Don José",
                    "price": 170,
                    "distance_km": 1.2,
                    "rating": 3.8,
                    "reviews": 23
                },
                {
                    "name": "Restaurante La Casona",
                    "price": 195,
                    "distance_km": 1.8,
                    "rating": 4.5,
                    "reviews": 67
                }
            ]
        
        return []
    
    def _calculate_recommended_price(self, avg_price: float, ratings: List[float],
                                    prices: List[float]) -> float:
        """Calcula precio recomendado basado en mercado"""
        # Si eres nuevo, posicionarte ligeramente debajo del promedio
        # pero no el más barato
        median_price = sorted(prices)[len(prices)//2]
        
        # Estrategia: posicionarse en el percentil 40 (ligeramente bajo)
        recommended = avg_price * 0.95
        
        return max(recommended, min(prices) * 1.05)  # No ser el más barato
    
    def _pricing_strategy(self, market_avg: float, recommended: float) -> str:
        """Determina estrategia de precio"""
        diff_pct = ((recommended - market_avg) / market_avg) * 100
        
        if diff_pct < -10:
            return "PENETRACIÓN (precio bajo para ganar mercado)"
        elif diff_pct < -2:
            return "COMPETITIVA (ligeramente por debajo del promedio)"
        elif diff_pct < 2:
            return "NEUTRAL (precio de mercado)"
        elif diff_pct < 10:
            return "PREMIUM (por encima del promedio)"
        else:
            return "LUJO (precio alto, requiere diferenciación fuerte)"
    
    def _pricing_reasoning(self, competitors: List[Dict], avg_price: float) -> str:
        """Genera razonamiento de la recomendación"""
        if not competitors:
            return "Sin competencia cercana - puedes posicionarte como prefieras"
        
        # Analizar ratings
        high_rated = [c for c in competitors if c.get("rating", 0) >= 4.0]
        
        if len(high_rated) > len(competitors) / 2:
            return f"Competencia fuerte ({len(high_rated)} con rating 4.0+). Recomendamos precio competitivo y enfoque en calidad."
        else:
            return f"Oportunidad: competencia con ratings bajos. Precio ligeramente superior con mejor servicio puede captar mercado."
    
    def _assess_competition_level(self, num_competitors: int) -> str:
        """Evalúa nivel de competencia"""
        if num_competitors == 0:
            return "NULA"
        elif num_competitors <= 2:
            return "BAJA"
        elif num_competitors <= 5:
            return "MEDIA"
        elif num_competitors <= 10:
            return "ALTA"
        else:
            return "MUY ALTA"
    
    def get_demand_forecast(self, product: str, region: str, days_ahead: int = 7) -> Dict:
        """
        Predice demanda para los próximos días
        
        Args:
            product: Producto
            region: Región
            days_ahead: Días a predecir
        
        Returns:
            Dict con pronóstico de demanda
        """
        try:
            forecast = []
            today = datetime.now()
            
            for i in range(days_ahead):
                date = today + timedelta(days=i)
                day_name = date.strftime("%A")
                
                # Lógica simple: fines de semana = demanda alta
                if day_name in ["Friday", "Saturday", "Sunday"]:
                    demand_level = "ALTA"
                    multiplier = 1.3
                    confidence = 0.85
                elif day_name == "Monday":
                    demand_level = "BAJA"
                    multiplier = 0.7
                    confidence = 0.80
                else:
                    demand_level = "NORMAL"
                    multiplier = 1.0
                    confidence = 0.75
                
                forecast.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "day": day_name,
                    "demand_level": demand_level,
                    "multiplier": multiplier,
                    "confidence": confidence
                })
            
            return {
                "product": product,
                "region": region,
                "forecast": forecast,
                "trend": "Incremento hacia fin de semana",
                "peak_days": ["Friday", "Saturday", "Sunday"],
                "low_days": ["Monday", "Tuesday"],
                "recommendation": "Aumenta stock jueves-viernes para fin de semana"
            }
        
        except Exception as e:
            logger.error(f"Error en pronóstico de demanda: {str(e)}")
            return {"error": str(e)}
    
    def get_seasonal_trends(self, product: str) -> Dict:
        """
        Retorna tendencias estacionales para un producto
        
        Args:
            product: Producto
        
        Returns:
            Dict con tendencias estacionales
        """
        try:
            # Datos de estacionalidad típicos en Bolivia
            seasonal_patterns = {
                "restaurant": {
                    "enero": -15,  # Baja post-navidad
                    "febrero": -10,  # Carnaval variable
                    "marzo": 15,  # Carnaval
                    "abril": 5,
                    "mayo": 0,
                    "junio": 10,  # Inicio temporada seca
                    "julio": 15,  # Temporada seca alta
                    "agosto": 10,
                    "septiembre": 5,
                    "octubre": 0,
                    "noviembre": 20,  # Pre-navidad
                    "diciembre": 45  # Navidad/Año nuevo
                },
                "turismo": {
                    "enero": 10,
                    "febrero": 25,  # Carnaval
                    "marzo": 15,
                    "abril": 5,
                    "mayo": -5,
                    "junio": 30,  # Temporada alta
                    "julio": 35,
                    "agosto": 25,
                    "septiembre": 0,
                    "octubre": -10,
                    "noviembre": 5,
                    "diciembre": 20
                },
                "retail": {
                    "enero": -20,  # Post-compras navideñas
                    "febrero": -5,
                    "marzo": 10,
                    "abril": 5,
                    "mayo": 15,  # Día de la madre
                    "junio": 10,  # Día del padre
                    "julio": 5,
                    "agosto": 0,
                    "septiembre": 5,
                    "octubre": 10,
                    "noviembre": 30,  # Black Friday
                    "diciembre": 50  # Navidad
                }
            }
            
            # Buscar patrón más cercano
            product_lower = product.lower()
            pattern_key = None
            
            for key in seasonal_patterns.keys():
                if key in product_lower or product_lower in key:
                    pattern_key = key
                    break
            
            if not pattern_key:
                pattern_key = "retail"  # Default
            
            pattern = seasonal_patterns[pattern_key]
            
            # Identificar mejores y peores meses
            sorted_months = sorted(pattern.items(), key=lambda x: x[1], reverse=True)
            best_months = [m[0] for m in sorted_months[:3]]
            worst_months = [m[0] for m in sorted_months[-3:]]
            
            return {
                "product": product,
                "pattern_type": pattern_key,
                "monthly_variation": pattern,
                "best_months": best_months,
                "worst_months": worst_months,
                "annual_peak": sorted_months[0][0],
                "annual_low": sorted_months[-1][0],
                "recommendation": f"Prepara inventario extra en {', '.join(best_months)}"
            }
        
        except Exception as e:
            logger.error(f"Error en tendencias estacionales: {str(e)}")
            return {"error": str(e)}
    
    def compare_prices(self, product: str, cities: Optional[List[str]] = None) -> Dict:
        """
        Compara precios entre ciudades
        
        Args:
            product: Producto a comparar
            cities: Lista de ciudades (opcional, usa todas si no se especifica)
        
        Returns:
            Dict con comparación de precios
        """
        try:
            if cities is None:
                cities = list(self.prices_data.keys())
            
            comparison = {}
            prices_list = []
            
            for city in cities:
                price_info = self.get_product_price(product, city)
                if "error" not in price_info:
                    comparison[city] = price_info["current_price"]
                    prices_list.append(price_info["current_price"])
            
            if not prices_list:
                return {"error": "Producto no encontrado en ninguna ciudad"}
            
            avg_price = sum(prices_list) / len(prices_list)
            
            # Identificar ciudad más barata y más cara
            cheapest_city = min(comparison, key=comparison.get)
            expensive_city = max(comparison, key=comparison.get)
            
            return {
                "product": product,
                "comparison": comparison,
                "average_price": round(avg_price, 2),
                "cheapest_city": cheapest_city,
                "cheapest_price": comparison[cheapest_city],
                "most_expensive_city": expensive_city,
                "most_expensive_price": comparison[expensive_city],
                "price_difference": round(comparison[expensive_city] - comparison[cheapest_city], 2),
                "recommendation": f"Mejor precio en {cheapest_city} (Bs. {comparison[cheapest_city]})"
            }
        
        except Exception as e:
            logger.error(f"Error comparando precios: {str(e)}")
            return {"error": str(e)}


