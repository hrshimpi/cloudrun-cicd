from fastapi import FastAPI
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

# Lifespan events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event
    print("FastAPI application starting...")
    yield
    # Shutdown event
    print("FastAPI application shutting down...")

app = FastAPI(
    title="FastAPI Cloud Run App",
    description="FastAPI application on Google Cloud Run",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
async def home():
    """Root endpoint returning welcome message"""
    return {
        "message": "Hello, FastAPI! Welcome to my Cloud Run app.",
        "status": "running"
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return JSONResponse(
        status_code=200,
        content={"status": "OK", "health": "healthy"}
    )

@app.get("/api/v1/status")
async def status():
    """Get application status"""
    return {
        "status": "operational",
        "version": "1.0.0",
        "service": "fastapi-cloudrun"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)