"""
FastAPI Main Application
Sistema Multi-Agente para Emprendimientos Bolivianos
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time

from config import settings, logger
from database.postgres import init_db, close_db
from database.mongodb import init_mongodb, close_mongodb
from database.redis_client import init_redis, close_redis

# Importar modelos ANTES de init_db para que se registren en Base.metadata
from models import (
    User, Enterprise, Consultation,
    Conversation, ConversationMessage,
    Community, CommunityPost, CommunityComment,
    EntrepreneurProfile,
    AppPolicy, AppModule
)  # noqa: F401

# Importar routers
from routes import (
    auth, consultation, whatsapp, upload, health, 
    agents, tools, communication, audio,
    conversations, entrepreneurs, communities,
    kpis, policies
)


# Lifecycle events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    # Startup
    logger.info("🚀 Iniciando aplicación...")
    
    # Inicializar bases de datos (OPCIONAL - no bloquea si no están disponibles)
    try:
        await init_db()
        logger.info("✅ PostgreSQL conectado")
    except Exception as e:
        logger.warning(f"⚠️ PostgreSQL no disponible: {str(e)}")
        logger.info("ℹ️ El sistema funcionará sin persistencia de datos")
    
    try:
        await init_mongodb()
        logger.info("✅ MongoDB conectado")
    except Exception as e:
        logger.warning(f"⚠️ MongoDB no disponible: {str(e)}")
        logger.info("ℹ️ El sistema funcionará sin almacenamiento de documentos")
    
    try:
        await init_redis()
        logger.info("✅ Redis conectado")
    except Exception as e:
        logger.warning(f"⚠️ Redis no disponible: {str(e)}")
        logger.info("ℹ️ El sistema funcionará sin caché")
    
    logger.info("✨ Aplicación lista!")
    
    yield
    
    # Shutdown
    logger.info("👋 Cerrando aplicación...")
    try:
        await close_db()
    except:
        pass
    try:
        await close_mongodb()
    except:
        pass
    try:
        await close_redis()
    except:
        pass
    logger.info("✅ Recursos liberados")


# Crear aplicación FastAPI
app = FastAPI(
    title="Sistema Multi-Agente Bolivia",
    description="Plataforma de asesoría inteligente para emprendedores bolivianos",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)


# ===================================
# MIDDLEWARE
# ===================================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Agregar tiempo de procesamiento en headers"""
    start_time = time.time()
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        logger.info(
            f"{request.method} {request.url.path} "
            f"- Status: {response.status_code} "
            f"- Time: {process_time:.3f}s"
        )
        
        return response
    
    except Exception as e:
        logger.error(f"Error procesando request: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error"}
        )


# ===================================
# ROUTES
# ===================================

# Incluir routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(consultation.router, prefix="/api", tags=["Consultation"])
app.include_router(whatsapp.router, prefix="/api/whatsapp", tags=["WhatsApp"])
app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
app.include_router(agents.router, prefix="/api", tags=["Agents"])
app.include_router(tools.router, prefix="/api", tags=["Tools"])
app.include_router(communication.router, prefix="/api", tags=["Communication"])
app.include_router(audio.router, prefix="/api/audio", tags=["Audio"])
app.include_router(conversations.router, prefix="/api", tags=["Conversations"])
app.include_router(entrepreneurs.router, prefix="/api", tags=["Entrepreneurs"])
app.include_router(communities.router, prefix="/api", tags=["Communities"])
app.include_router(kpis.router, prefix="/api", tags=["KPIs"])
app.include_router(policies.router, prefix="/api", tags=["Policies"])


# ===================================
# ROOT ENDPOINT
# ===================================

@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "Sistema Multi-Agente Bolivia API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
        "status": "running"
    }


# ===================================
# ERROR HANDLERS
# ===================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Manejador global de excepciones"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


# ===================================
# STARTUP MESSAGE
# ===================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"🌍 Entorno: {settings.ENVIRONMENT}")
    logger.info(f"🔑 Gemini API configurado: {'✅' if settings.GEMINI_API_KEY else '❌'}")
    logger.info(f"📱 WhatsApp configurado: {'✅' if settings.WHAPI_TOKEN else '❌'}")
    
    uvicorn.run(
        "main:app",
        host=settings.FASTAPI_HOST,
        port=settings.FASTAPI_PORT,
        reload=settings.FASTAPI_RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )

