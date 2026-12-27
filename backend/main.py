from database import Base, engine
from routes_auth import router as auth_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes_matches import router as matches_router
from routes_websocket import router as websocket_router
from routes_predictions import router as predictions_router
from routes_chat import router as chat_router

app = FastAPI(
    title="Krikbuzz Live API",
    description="Real-time cricket match centre powered by AI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://krikbuzz-live-eosin-omega.vercel.app",
        "https://krikbuzz-live-git-main-krikbuzz-live-team.vercel.app",
        "https://krikbuzz-live-nj2ahqru6-krikbuzz-live-team.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)
app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)
app.include_router(predictions_router)
app.include_router(chat_router)
@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.get("/")
def home():
    return {
        "message": "Welcome to Krikbuzz Live API",
        "status": "running"
    }
