"""
Stock Market Application - Main FastAPI Application
"""

from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from src.routes import stocks_router, users_router, auth_router
from src.config.security import security_settings
from src.middleware.rate_limit import rate_limit_dependency
from src.middleware.audit_log import AuditLogger
import time

app = FastAPI(
    title="Stock Market API",
    description="Real-time stock market data API with production-ready security",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware with production settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=security_settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


# Add request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Include routers with rate limiting
app.include_router(stocks_router, dependencies=[Depends(rate_limit_dependency)])
app.include_router(users_router, dependencies=[Depends(rate_limit_dependency)])
app.include_router(auth_router, dependencies=[Depends(rate_limit_dependency)])


@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {"message": "Stock Market API", "status": "running", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "stock-market-api"}


@app.get("/api/status")
async def api_status():
    """API status information"""
    return {
        "api": "Stock Market API",
        "status": "active",
        "endpoints": {"websocket": "/ws", "health": "/health", "docs": "/docs"},
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
