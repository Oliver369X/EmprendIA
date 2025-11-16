"""
Tasks Tools - Herramientas del Agente de Tareas
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from uuid import uuid4

from config import logger


class TasksTools:
    """Herramientas para gestión de tareas y operaciones"""
    
    def __init__(self):
        # En producción, esto estaría en PostgreSQL
        self.tasks_db = {}
        self.inventory_db = {}
        self.reminders_db = {}
    
    def create_task(self, description: str, due_date: str, priority: str = "medium",
                   assigned_to: Optional[str] = None) -> Dict:
        """
        Crea nueva tarea
        
        Args:
            description: Descripción de la tarea
            due_date: Fecha límite (YYYY-MM-DD)
            priority: Prioridad (low, medium, high)
            assigned_to: A quién se asigna
        
        Returns:
            Dict con datos de la tarea creada
        """
        try:
            task_id = str(uuid4())
            task = {
                "task_id": task_id,
                "description": description,
                "due_date": due_date,
                "priority": priority,
                "assigned_to": assigned_to or "owner",
                "status": "pending",
                "created_at": datetime.now().isoformat()
            }
            
            self.tasks_db[task_id] = task
            
            return {
                "success": True,
                "task": task,
                "message": f"✅ Tarea creada: {description}"
            }
        
        except Exception as e:
            logger.error(f"Error creando tarea: {str(e)}")
            return {"error": str(e)}
    
    def get_sales_target(self, period: str, current_sales: float) -> Dict:
        """
        Obtiene meta de ventas y calcula progreso
        
        Args:
            period: Período (week, month)
            current_sales: Ventas actuales
        
        Returns:
            Dict con meta y progreso
        """
        try:
            # Metas predeterminadas (en producción vendrían de user settings)
            targets = {
                "week": 3000,
                "month": 12000
            }
            
            target = targets.get(period, 12000)
            progress_pct = (current_sales / target) * 100
            remaining = max(0, target - current_sales)
            
            status = "EXCELENTE" if progress_pct >= 100 else \
                    "BIEN" if progress_pct >= 80 else \
                    "REQUIERE ATENCIÓN" if progress_pct >= 50 else \
                    "CRÍTICO"
            
            return {
                "period": period,
                "target": target,
                "current_sales": current_sales,
                "progress_percentage": round(progress_pct, 2),
                "remaining": round(remaining, 2),
                "status": status,
                "recommendation": self._sales_recommendation(progress_pct, period)
            }
        
        except Exception as e:
            logger.error(f"Error obteniendo meta de ventas: {str(e)}")
            return {"error": str(e)}
    
    def _sales_recommendation(self, progress_pct: float, period: str) -> str:
        """Genera recomendación según progreso"""
        if progress_pct >= 100:
            return "🎉 ¡Meta alcanzada! Considera aumentar objetivo para próximo período"
        elif progress_pct >= 80:
            return "👍 Buen ritmo. Mantén el esfuerzo para cerrar fuerte"
        elif progress_pct >= 50:
            return "⚠️ Bajo el objetivo. Intensifica esfuerzos de ventas"
        else:
            return "🚨 Muy por debajo de meta. Revisa estrategia urgentemente"
    
    def track_inventory(self, product: str, quantity: int, operation: str = "check") -> Dict:
        """
        Rastrea inventario
        
        Args:
            product: Producto
            quantity: Cantidad
            operation: Operación (check, add, remove)
        
        Returns:
            Dict con estado del inventario
        """
        try:
            if product not in self.inventory_db:
                self.inventory_db[product] = {
                    "quantity": 0,
                    "min_stock": 10,
                    "last_updated": datetime.now().isoformat()
                }
            
            inventory = self.inventory_db[product]
            
            if operation == "add":
                inventory["quantity"] += quantity
            elif operation == "remove":
                inventory["quantity"] = max(0, inventory["quantity"] - quantity)
            
            inventory["last_updated"] = datetime.now().isoformat()
            
            # Verificar stock bajo
            low_stock_alert = inventory["quantity"] <= inventory["min_stock"]
            
            return {
                "product": product,
                "current_stock": inventory["quantity"],
                "min_stock_threshold": inventory["min_stock"],
                "low_stock_alert": low_stock_alert,
                "recommendation": "🔔 Reabastecer urgente" if low_stock_alert else "✅ Stock OK",
                "last_updated": inventory["last_updated"]
            }
        
        except Exception as e:
            logger.error(f"Error rastreando inventario: {str(e)}")
            return {"error": str(e)}
    
    def set_reminder(self, description: str, remind_date: str, recurrence: str = "once") -> Dict:
        """
        Configura recordatorio
        
        Args:
            description: Descripción del recordatorio
            remind_date: Fecha (YYYY-MM-DD HH:MM)
            recurrence: Recurrencia (once, daily, weekly, monthly)
        
        Returns:
            Dict con datos del recordatorio
        """
        try:
            reminder_id = str(uuid4())
            reminder = {
                "reminder_id": reminder_id,
                "description": description,
                "remind_date": remind_date,
                "recurrence": recurrence,
                "status": "active",
                "created_at": datetime.now().isoformat()
            }
            
            self.reminders_db[reminder_id] = reminder
            
            return {
                "success": True,
                "reminder": reminder,
                "message": f"⏰ Recordatorio configurado: {description}"
            }
        
        except Exception as e:
            logger.error(f"Error configurando recordatorio: {str(e)}")
            return {"error": str(e)}
    
    def get_performance_metrics(self, period_days: int = 30) -> Dict:
        """
        Obtiene métricas de rendimiento
        
        Args:
            period_days: Período en días
        
        Returns:
            Dict con métricas
        """
        try:
            # Datos simulados (en producción vendrían de BD)
            return {
                "period_days": period_days,
                "metrics": {
                    "tasks_completed": 45,
                    "tasks_pending": 12,
                    "completion_rate": 78.9,
                    "average_sales_day": 400,
                    "best_day": "viernes",
                    "trend": "creciente"
                },
                "recommendation": "📈 Rendimiento sólido. Mantén el enfoque en completar tareas pendientes."
            }
        
        except Exception as e:
            logger.error(f"Error obteniendo métricas: {str(e)}")
            return {"error": str(e)}


