"""
Consultation Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class ConsultationCreate(BaseModel):
    """Schema para crear consulta"""
    query: str = Field(..., description="Consulta del usuario")
    enterprise_id: Optional[UUID] = None
    source: str = Field(default="api", description="Canal de origen: api, whatsapp, web")


class ConsultationResponse(BaseModel):
    """Schema de respuesta de consulta"""
    id: UUID
    query: str
    consultation_type: str
    status: str
    response: Optional[Dict[str, Any]] = None
    agents_used: Optional[List[str]] = None
    processing_time_seconds: Optional[float] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    """Request para procesar consulta"""
    query: str = Field(..., description="Pregunta o consulta del usuario")
    entrepreneur_id: Optional[str] = Field(None, description="ID del emprendedor (opcional)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "¿Cuánto presupuesto necesito para abrir un restaurante con 20,000 Bs?",
                "entrepreneur_id": "user_001"
            }
        }


class QueryResponse(BaseModel):
    """Respuesta de consulta procesada"""
    status: str
    query_intent: str
    agent_insights: Dict[str, Any]
    recommendations: List[str]
    warnings: List[str]
    next_steps: List[Dict[str, str]]
    timestamp: datetime
    processing_time: float
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "query_intent": "FINANCIAL_ANALYSIS",
                "agent_insights": {
                    "financial": {
                        "recommendation": "Necesitas Bs. 27,000 total"
                    }
                },
                "recommendations": ["Formalizar como S.R.L.", "Solicitar microcrédito"],
                "warnings": [],
                "next_steps": [
                    {"action": "Elaborar minuta", "timeline": "Esta semana"}
                ],
                "timestamp": "2025-11-16T10:00:00Z",
                "processing_time": 3.5
            }
        }


