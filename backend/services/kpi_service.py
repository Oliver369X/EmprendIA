"""
KPI Service - Calcula métricas y KPIs del emprendedor
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from models.enterprise import Enterprise
from models.conversation import Conversation, ConversationMessage
from models.entrepreneur_profile import EntrepreneurProfile
from config import logger


class KPIService:
    """Calcula KPIs y métricas del emprendedor"""
    
    async def calculate_entrepreneur_kpis(
        self,
        entrepreneur_id: str,
        db: AsyncSession
    ) -> Dict[str, Any]:
        """
        Calcula todos los KPIs de un emprendedor
        
        Args:
            entrepreneur_id: ID del emprendedor
            db: Sesión de base de datos
        
        Returns:
            Dict con todos los KPIs
        """
        try:
            from uuid import UUID
            
            # Obtener emprendimientos
            enterprises_result = await db.execute(
                select(Enterprise).where(Enterprise.user_id == UUID(entrepreneur_id))
            )
            enterprises = enterprises_result.scalars().all()
            
            # Obtener conversaciones
            conversations_result = await db.execute(
                select(func.count(Conversation.id))
                .where(Conversation.entrepreneur_id == UUID(entrepreneur_id))
            )
            total_conversations = conversations_result.scalar() or 0
            
            # Obtener mensajes
            messages_result = await db.execute(
                select(func.count(ConversationMessage.id))
                .join(Conversation)
                .where(Conversation.entrepreneur_id == UUID(entrepreneur_id))
            )
            total_messages = messages_result.scalar() or 0
            
            # Calcular KPIs financieros
            financial_kpis = self._calculate_financial_kpis(enterprises)
            
            # Calcular KPIs de actividad
            activity_kpis = await self._calculate_activity_kpis(
                entrepreneur_id, db, total_conversations, total_messages
            )
            
            # Calcular KPIs de crecimiento
            growth_kpis = self._calculate_growth_kpis(enterprises)
            
            # Calcular KPIs de formalización
            formalization_kpis = self._calculate_formalization_kpis(enterprises)
            
            return {
                "entrepreneur_id": entrepreneur_id,
                "calculated_at": datetime.now().isoformat(),
                "financial": financial_kpis,
                "activity": activity_kpis,
                "growth": growth_kpis,
                "formalization": formalization_kpis,
                "overall_score": self._calculate_overall_score(
                    financial_kpis,
                    activity_kpis,
                    growth_kpis,
                    formalization_kpis
                )
            }
        
        except Exception as e:
            logger.error(f"❌ Error calculando KPIs: {str(e)}")
            return {
                "error": str(e),
                "entrepreneur_id": entrepreneur_id
            }
    
    def _calculate_financial_kpis(self, enterprises: List[Enterprise]) -> Dict[str, Any]:
        """Calcula KPIs financieros"""
        if not enterprises:
            return {
                "total_capital": 0,
                "total_monthly_sales": 0,
                "total_monthly_costs": 0,
                "average_profit_margin": 0,
                "total_enterprises": 0
            }
        
        total_capital = sum(ent.initial_capital or 0 for ent in enterprises)
        total_sales = sum(ent.monthly_sales or 0 for ent in enterprises)
        total_costs = sum(ent.monthly_costs or 0 for ent in enterprises)
        
        profit = total_sales - total_costs
        profit_margin = (profit / total_sales * 100) if total_sales > 0 else 0
        
        return {
            "total_capital": float(total_capital),
            "total_monthly_sales": float(total_sales),
            "total_monthly_costs": float(total_costs),
            "monthly_profit": float(profit),
            "average_profit_margin": round(profit_margin, 2),
            "total_enterprises": len(enterprises),
            "break_even_analysis": {
                "needs_sales": float(total_costs) if total_costs > 0 else 0,
                "current_sales": float(total_sales),
                "status": "positive" if profit > 0 else "negative"
            }
        }
    
    async def _calculate_activity_kpis(
        self,
        entrepreneur_id: str,
        db: AsyncSession,
        total_conversations: int,
        total_messages: int
    ) -> Dict[str, Any]:
        """Calcula KPIs de actividad"""
        from uuid import UUID
        from datetime import datetime, timedelta
        
        # Conversaciones en últimos 30 días
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        recent_conv_result = await db.execute(
            select(func.count(Conversation.id))
            .where(
                and_(
                    Conversation.entrepreneur_id == UUID(entrepreneur_id),
                    Conversation.created_at >= thirty_days_ago
                )
            )
        )
        recent_conversations = recent_conv_result.scalar() or 0
        
        # Promedio de mensajes por conversación
        avg_messages_per_conv = (
            total_messages / total_conversations
            if total_conversations > 0 else 0
        )
        
        return {
            "total_conversations": total_conversations,
            "total_messages": total_messages,
            "recent_conversations_30d": recent_conversations,
            "avg_messages_per_conversation": round(avg_messages_per_conv, 2),
            "activity_level": self._get_activity_level(recent_conversations)
        }
    
    def _calculate_growth_kpis(self, enterprises: List[Enterprise]) -> Dict[str, Any]:
        """Calcula KPIs de crecimiento"""
        if not enterprises:
            return {
                "total_enterprises": 0,
                "growth_potential": "low"
            }
        
        # Analizar tipos de negocio
        business_types = {}
        for ent in enterprises:
            bt = ent.business_type
            business_types[bt] = business_types.get(bt, 0) + 1
        
        # Calcular potencial de crecimiento
        total_sales = sum(ent.monthly_sales or 0 for ent in enterprises)
        growth_potential = "high" if total_sales > 10000 else "medium" if total_sales > 5000 else "low"
        
        return {
            "total_enterprises": len(enterprises),
            "business_types": business_types,
            "diversification_score": len(business_types),
            "growth_potential": growth_potential,
            "recommendations": self._get_growth_recommendations(enterprises)
        }
    
    def _calculate_formalization_kpis(self, enterprises: List[Enterprise]) -> Dict[str, Any]:
        """Calcula KPIs de formalización"""
        if not enterprises:
            return {
                "formalization_rate": 0,
                "status": "not_started"
            }
        
        formalized = sum(1 for ent in enterprises if ent.is_formalized)
        formalization_rate = (formalized / len(enterprises)) * 100
        
        # Estructuras legales
        legal_structures = {}
        for ent in enterprises:
            if ent.legal_structure:
                ls = ent.legal_structure
                legal_structures[ls] = legal_structures.get(ls, 0) + 1
        
        status = "excellent" if formalization_rate == 100 else \
                 "good" if formalization_rate >= 50 else \
                 "needs_improvement"
        
        return {
            "total_enterprises": len(enterprises),
            "formalized": formalized,
            "not_formalized": len(enterprises) - formalized,
            "formalization_rate": round(formalization_rate, 2),
            "legal_structures": legal_structures,
            "status": status,
            "recommendations": self._get_formalization_recommendations(formalization_rate)
        }
    
    def _calculate_overall_score(
        self,
        financial: Dict,
        activity: Dict,
        growth: Dict,
        formalization: Dict
    ) -> Dict[str, Any]:
        """Calcula score general"""
        scores = []
        
        # Score financiero (0-25)
        if financial.get("total_monthly_sales", 0) > 0:
            profit_margin = financial.get("average_profit_margin", 0)
            financial_score = min(25, max(0, profit_margin / 4))
            scores.append(("financial", financial_score))
        
        # Score de actividad (0-25)
        activity_level = activity.get("activity_level", "low")
        activity_scores = {"high": 25, "medium": 15, "low": 5}
        scores.append(("activity", activity_scores.get(activity_level, 5)))
        
        # Score de crecimiento (0-25)
        growth_potential = growth.get("growth_potential", "low")
        growth_scores = {"high": 25, "medium": 15, "low": 5}
        scores.append(("growth", growth_scores.get(growth_potential, 5)))
        
        # Score de formalización (0-25)
        formalization_rate = formalization.get("formalization_rate", 0)
        formalization_score = min(25, formalization_rate / 4)
        scores.append(("formalization", formalization_score))
        
        total_score = sum(score for _, score in scores)
        
        return {
            "total": round(total_score, 2),
            "max": 100,
            "percentage": round((total_score / 100) * 100, 2),
            "breakdown": dict(scores),
            "level": self._get_score_level(total_score)
        }
    
    def _get_activity_level(self, recent_conversations: int) -> str:
        """Determina nivel de actividad"""
        if recent_conversations >= 10:
            return "high"
        elif recent_conversations >= 5:
            return "medium"
        else:
            return "low"
    
    def _get_score_level(self, score: float) -> str:
        """Determina nivel del score"""
        if score >= 80:
            return "excellent"
        elif score >= 60:
            return "good"
        elif score >= 40:
            return "fair"
        else:
            return "needs_improvement"
    
    def _get_growth_recommendations(self, enterprises: List[Enterprise]) -> List[str]:
        """Genera recomendaciones de crecimiento"""
        recommendations = []
        
        if len(enterprises) == 1:
            recommendations.append("Considera diversificar con un segundo emprendimiento")
        
        total_sales = sum(ent.monthly_sales or 0 for ent in enterprises)
        if total_sales < 5000:
            recommendations.append("Enfócate en aumentar ventas mensuales")
        
        return recommendations
    
    def _get_formalization_recommendations(self, rate: float) -> List[str]:
        """Genera recomendaciones de formalización"""
        recommendations = []
        
        if rate < 50:
            recommendations.append("Prioriza la formalización de tus emprendimientos")
            recommendations.append("Consulta con el agente regulatorio sobre pasos de formalización")
        
        if rate == 0:
            recommendations.append("Inicia el proceso de formalización para mayor seguridad legal")
        
        return recommendations


# Instancia global
kpi_service = KPIService()



