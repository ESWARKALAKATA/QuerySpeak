from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.common.settings import settings
from src.infrastructure.db.sqlite import init_db
from src.interfaces.api.routers.query_router import router as query_router
from src.interfaces.api.routers.meta_router import router as meta_router
import logging

logging.basicConfig(level=logging.DEBUG)

app = FastAPI(title="QuerySpeak (NL2SQL)", version="0.1.0")
# Add CORS (safe defaults for local dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(query_router, prefix="/api")
app.include_router(meta_router, prefix="/api")

# Health
@app.get("/health")
def health():
    return {"status": "ok", "model": settings.ollama_model}
