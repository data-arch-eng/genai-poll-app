from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database.database import engine
from app.models.base import Base
from app.api import polls, chat, analytics, export
from app.websockets.poll_updates import poll_manager

# Import models to ensure they're registered
from app.models.poll import Poll
from app.models.response import Response


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Starting GenAI Poll App - Enhanced")
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")
    yield
    # Shutdown
    print("👋 Shutting down GenAI Poll App")

app = FastAPI(title="GenAI Poll App - Enhanced", version="2.0.0", lifespan=lifespan)

# CORS Configuration
origins = [
    "http://localhost",
    "http://localhost:8000",
    "http://localhost:8080",
    "http://127.0.0.1",
    "http://127.0.0.1:8000",
    "http://127.0.0.1:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(polls.router, prefix="/api/polls", tags=["polls"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(export.router, prefix="/api/export", tags=["export"])

# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    print(f"🔌 WebSocket connection attempt from: {websocket.client}")
    await poll_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            print(f"📨 Received WebSocket data: {data}")
            await websocket.send_json({"type": "pong", "message": "received"})
    except WebSocketDisconnect:
        print("🔌 WebSocket client disconnected")
        poll_manager.disconnect(websocket)
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
        poll_manager.disconnect(websocket)

@app.get("/")
async def root():
    return {
        "message": "GenAI Poll App API - Enhanced",
        "version": "2.0.0",
        "docs": "/docs",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "GenAI Poll App",
        "version": "2.0.0",
        "database": "connected",
        "websocket_connections": len(poll_manager.active_connections)
    }

@app.get("/api/status")
async def api_status():
    """API status endpoint with detailed information"""
    return {
        "api_status": "operational",
        "version": "2.0.0",
        "endpoints": {
            "polls": "/api/polls",
            "chat": "/api/chat",
            "analytics": "/api/analytics",
            "export": "/api/export",
            "websocket": "/ws"
        },
        "active_websocket_connections": len(poll_manager.active_connections),
        "cors_enabled": True,
        "allowed_origins": origins
    }