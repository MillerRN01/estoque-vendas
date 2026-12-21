import csv
import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

from config.settings import get_settings
from src.database import init_db, SessionLocal
from src.models.entities import Produto
from src.api.produtos import router as produtos_router
from src.api.vendas import router as vendas_router
from src.api.auth import router as auth_router

settings = get_settings()

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    weak_values = {
        "change-me-in-production", "admin", "password", "",
        "troque-por-uma-senha-forte",
        "gere-uma-chave-secreta-de-pelo-menos-32-caracteres",
    }
    if len(settings.jwt_secret) < 32 or settings.jwt_secret.lower() in weak_values:
        raise RuntimeError("JWT_SECRET deve ter pelo menos 32 caracteres e nao pode usar valor padrao")
    if not settings.admin_user or not settings.admin_pass or settings.admin_pass.lower() in weak_values:
        raise RuntimeError("ADMIN_USER e ADMIN_PASS devem ser configurados com valores seguros")
    if settings.environment == "production" and settings.cors_origins == "*":
        raise RuntimeError("CORS_ORIGINS deve ser explicitamente configurado em producao")
    init_db()
    seed_data()
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()] if settings.cors_origins != "*" else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=[] if origins == ["*"] and settings.environment == "production" else origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


PUBLIC_PATHS = {"/health", "/", "/docs", "/redoc", "/openapi.json", "/auth/login"}
PUBLIC_PREFIXES = ("/data/images/", "/ui")


@app.middleware("http")
async def auth_guard(request: Request, call_next):
    path = request.url.path
    # Preflight CORS nunca envia credenciais; precisa chegar ao CORSMiddleware.
    if request.method == "OPTIONS":
        return await call_next(request)
    if path in PUBLIC_PATHS or path.startswith(PUBLIC_PREFIXES):
        return await call_next(request)
    # API key
    if settings.api_key and request.headers.get("X-API-Key") == settings.api_key:
        return await call_next(request)
    # JWT Bearer
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        try:
            import jwt
            jwt.decode(auth[7:], settings.jwt_secret, algorithms=["HS256"])
            return await call_next(request)
        except Exception:
            pass
    return JSONResponse(status_code=401, content={"detail": "Nao autorizado"})


app.include_router(auth_router)
app.include_router(produtos_router)
app.include_router(vendas_router)

from fastapi.staticfiles import StaticFiles
from pathlib import Path

# montar arquivos estaticos (imagens e interface web local)
project_root = Path(__file__).resolve().parents[2]
img_dir = project_root / "data" / "images"
img_dir.mkdir(parents=True, exist_ok=True)
app.mount("/data/images", StaticFiles(directory=str(img_dir)), name="images")
ui_dir = project_root / "docs"
if ui_dir.exists():
    app.mount("/ui", StaticFiles(directory=str(ui_dir), html=True), name="ui")


def seed_data():
    db = SessionLocal()
    try:
        if db.query(Produto).count() > 0:
            return
        csv_path = Path(__file__).resolve().parents[2] / "data" / "grocery_inventory_sales.csv"
        if not csv_path.exists():
            return
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    preco = float(row["Unit_Price"].replace("$", "").strip())
                except Exception:
                    preco = 0.0
                try:
                    estoque = int(float(row["Stock_Quantity"]))
                except Exception:
                    estoque = 0
                try:
                    minimo = int(float(row["Reorder_Level"]))
                except Exception:
                    minimo = 0
                prod = Produto(
                    nome=row["Product_Name"],
                    sku=row["Product_ID"],
                    categoria=row["Catagory"],
                    preco=preco,
                    custo=round(preco * 0.6, 2),
                    estoque=estoque,
                    estoque_minimo=minimo,
                    validade=row.get("Expiration_Date", ""),
                    embalagem_qtd=int(float(row.get("Reorder_Quantity", 1) or 1)),
                    imagem_url=f"https://picsum.photos/seed/{row['Product_ID']}/300/200",
                )
                db.add(prod)
        db.commit()
        print("Seed de produtos concluido.")
    finally:
        db.close()




@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}


@app.get("/", response_class=HTMLResponse)
def root():
    return "<html><body style='font-family:sans-serif;padding:2rem'><h1>API online</h1><p>Documentacao em <a href='/docs'>/docs</a></p></body></html>"

