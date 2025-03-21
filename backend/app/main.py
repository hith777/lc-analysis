from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from app.db.database import engine, Base
from app.api.routes import auth, problems, solutions, analysis
from app.core.logging_config import setup_logging
from app.middleware.logging_middleware import LoggingMiddleware
import logging

# Setup logging
setup_logging(log_level="INFO")
logger = logging.getLogger(__name__)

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
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    logger.error(f"Validation error: {errors}")
    # Format validation errors for better readability
    error_messages = []
    for error in errors:
        field = " -> ".join(str(loc) for loc in error.get("loc", []))
        msg = error.get("msg", "Validation error")
        error_messages.append(f"{field}: {msg}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": error_messages if error_messages else errors}
    )


# Handle all other exceptions (excluding HTTPException which FastAPI handles automatically)
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    # FastAPI's HTTPException is actually a subclass of Exception
    # We need to check for it and let FastAPI handle it
    from fastapi import HTTPException
    
    print(f"[EXCEPTION_HANDLER] ========== EXCEPTION CAUGHT ==========")
    print(f"[EXCEPTION_HANDLER] Exception type: {type(exc).__name__}")
    print(f"[EXCEPTION_HANDLER] Exception message: {str(exc)}")
    print(f"[EXCEPTION_HANDLER] Request path: {request.url.path}")
    print(f"[EXCEPTION_HANDLER] Request method: {request.method}")
    
    if isinstance(exc, HTTPException):
        print(f"[EXCEPTION_HANDLER] HTTPException: {exc.status_code} - {exc.detail}")
        # Return JSON response for HTTPException
        try:
            return JSONResponse(
                status_code=exc.status_code,
                content={"detail": str(exc.detail)},
                headers=exc.headers if hasattr(exc, 'headers') and exc.headers else {}
            )
        except Exception as e:
            print(f"[EXCEPTION_HANDLER] Error creating JSONResponse for HTTPException: {e}")
            # Fallback to plain text if JSON fails
            from fastapi.responses import Response
            return Response(
                content=f"Error: {exc.detail}",
                status_code=exc.status_code,
                media_type="application/json"
            )
    
    # Handle all other unexpected exceptions
    error_type = type(exc).__name__
    error_message = str(exc)
    print(f"[EXCEPTION_HANDLER] Unhandled exception: {error_type}: {error_message}")
    logger.error(f"Unhandled exception: {error_type}: {error_message}", exc_info=True)
    
    # Return detailed error for debugging
    try:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": f"Internal server error: {error_type}: {error_message}"}
        )
    except Exception as e:
        print(f"[EXCEPTION_HANDLER] Error creating JSONResponse: {e}")
        # Last resort: return plain text
        from fastapi.responses import Response
        return Response(
            content=f"Internal server error: {error_type}: {error_message}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            media_type="application/json"
        )

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(problems.router, prefix="/api/problems", tags=["problems"])
app.include_router(solutions.router, prefix="/api/solutions", tags=["solutions"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])


@app.get("/")
async def root():
    return {"message": "LeetCode Problem Analysis Platform API"}


@app.get("/test")
async def test():
    """Simple test endpoint to verify backend is working"""
    return {"status": "ok", "message": "Backend is responding"}


@app.post("/api/debug/echo")
async def echo(request: Request):
    """Echo endpoint to test request/response flow"""
    try:
        body = await request.json()
        logger.info(f"Echo endpoint received: {body}")
        return {
            "status": "ok",
            "received": body,
            "message": "Backend received your request successfully"
        }
    except Exception as e:
        logger.error(f"Echo endpoint error: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__
        }


@app.get("/api/debug/test-password-hash")
async def test_password_hash():
    """Test endpoint to verify password hashing works"""
    from app.api.routes.auth import get_password_hash
    
    try:
        test_password = "testpass123"
        logger.info(f"Testing password hash with: {test_password}")
        password_bytes = test_password.encode('utf-8')
        logger.info(f"Password bytes length: {len(password_bytes)}")
        hashed = get_password_hash(test_password)
        logger.info("Password hashing succeeded")
        return {
            "status": "success",
            "message": "Password hashing works",
            "password_length": len(test_password),
            "password_bytes": len(password_bytes),
            "hash_prefix": hashed[:20] + "..."
        }
    except Exception as e:
        error_msg = str(e)
        error_type = type(e).__name__
        logger.error(f"Password hash test failed: {error_type}: {error_msg}", exc_info=True)
        return {
            "status": "error",
            "error": error_msg,
            "error_type": error_type
        }


@app.get("/health")
async def health_check():
    """Health check endpoint with database connectivity check"""
    from app.db.database import engine, SessionLocal
    from sqlalchemy import text
    from app.models.user import User
    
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
        
        # Check if we can query User table
        try:
            db = SessionLocal()
            user_count = db.query(User).count()
            db.close()
            health_status["user_table"] = "accessible"
            health_status["user_count"] = user_count
        except Exception as e:
            health_status["user_table"] = "error"
            health_status["user_table_error"] = str(e)
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["database"] = "disconnected"
        health_status["database_error"] = str(e)
    
    return health_status

