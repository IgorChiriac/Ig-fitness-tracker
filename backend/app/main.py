from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import sync, health, chat, documents

# Create FastAPI app
app = FastAPI(
    title="Health Fitness Tracker API",
    description="API for tracking fitness data from Garmin and analyzing with Claude AI",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(sync.router)
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(documents.router)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "app": "Health Fitness Tracker API"
    }

@app.get("/health")
async def health_check():
    """Basic health check"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
