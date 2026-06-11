from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import init_db
from .config import CORS_ORIGINS
from .routers import grammars, cfg_parse, dep_parse, corpora

app = FastAPI(title="NLP 句法分析教学工具", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(grammars.router)
app.include_router(cfg_parse.router)
app.include_router(dep_parse.router)
app.include_router(corpora.router)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok"}
