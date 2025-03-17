from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine, Base
from app.api.routes import auth, problems, solutions, analysis
from app.core.logging_config import setup_logging
from app.middleware.logging_middleware import LoggingMiddleware

# Setup logging
setup_logging(log_level="INFO")

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LeetCode Problem Analysis Platform",
    description="A platform that analyzes how you solve problems, not just whether you solved them",
    version="1.0.0"
)

# Request logging middleware (must be first)
app.add_middleware(LoggingMiddleware)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(problems.router, prefix="/api/problems", tags=["problems"])
app.include_router(solutions.router, prefix="/api/solutions", tags=["solutions"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])


@app.get("/")
async def root():
    return {"message": "LeetCode Problem Analysis Platform API"}


@app.get("/health")
async def health_check():
    """Health check endpoint with database connectivity check"""
    from app.db.database import engine
    from sqlalchemy import text
    
    health_status = {
        "status": "healthy",
        "api": "operational"
    }
    
    # Check database connection
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
        health_status["database"] = "connected"
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["database"] = "disconnected"
        health_status["database_error"] = str(e)
    
    return health_status

