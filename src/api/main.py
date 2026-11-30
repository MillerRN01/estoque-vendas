from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from config.settings import get_settings
from src.database import init_db
from src.api.produtos import router as produtos_router
from src.api.vendas import router as vendas_router

settings = get_settings()

app = FastAPI(title=settings.app_name, debug=settings.debug)

origins = [o.strip() for o in settings.cors_origins.split(",")] if settings.cors_origins != "*" else []
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def api_key_guard(request: Request, call_next):
    if settings.api_key and request.url.path not in ("/health", "/"):
        if request.headers.get("X-API-Key") != settings.api_key:
            raise HTTPException(status_code=401, detail="API key invalida ou ausente")
    return await call_next(request)


app.include_router(produtos_router)
app.include_router(vendas_router)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}


@app.get("/")
def root():
    return {"message": "Estoque e Vendas API - use /docs"}
