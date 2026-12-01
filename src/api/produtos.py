from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
import shutil
from pathlib import Path
import uuid
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

from src.database import get_db
from src.models.entities import Produto, MovimentacaoEstoque

router = APIRouter(prefix="/produtos", tags=["produtos"])


class ProdutoIn(BaseModel):
    nome: str = Field(min_length=1, max_length=120)
    sku: str = Field(min_length=1, max_length=60)
    categoria: str = Field(default="", max_length=80)
    preco: float = Field(default=0.0, ge=0)
    custo: float = Field(default=0.0, ge=0)
    estoque: int = Field(default=0, ge=0)
    estoque_minimo: int = Field(default=0, ge=0)
    validade: str = Field(default="", max_length=30)
    embalagem_qtd: int = Field(default=1, ge=1)
    imagem_url: str = Field(default="", max_length=500)


class ProdutoOut(ProdutoIn):
    id: int
    created_at: Optional[datetime] = None


class MovimentacaoIn(BaseModel):
    tipo: str  # entrada / saida / ajuste
    quantidade: int = Field(gt=0)
    observacao: str = Field(default="", max_length=300)


@router.get("/", response_model=List[ProdutoOut])
def listar(db: Session = Depends(get_db), categoria: Optional[str] = None, baixo: bool = False):
    q = db.query(Produto)
    if categoria:
        q = q.filter(Produto.categoria == categoria)
    items = q.all()
    if baixo:
        items = [p for p in items if p.estoque <= p.estoque_minimo]
    return items


@router.post("/", response_model=ProdutoOut, status_code=201)
def criar(p: ProdutoIn, db: Session = Depends(get_db)):
    if db.query(Produto).filter(Produto.sku == p.sku).first():
        raise HTTPException(400, "SKU ja existe")
    obj = Produto(**p.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    # movimentacao inicial
    if p.estoque > 0:
        db.add(MovimentacaoEstoque(produto_id=obj.id, tipo="entrada", quantidade=p.estoque, observacao="estoque inicial"))
        db.commit()
    return obj


@router.get("/{pid}", response_model=ProdutoOut)
def obter(pid: int, db: Session = Depends(get_db)):
    obj = db.query(Produto).filter(Produto.id == pid).first()
    if not obj:
        raise HTTPException(404, "Produto nao encontrado")
    return obj


@router.put("/{pid}", response_model=ProdutoOut)
def atualizar(pid: int, p: ProdutoIn, db: Session = Depends(get_db)):
    obj = db.query(Produto).filter(Produto.id == pid).first()
    if not obj:
        raise HTTPException(404, "Produto nao encontrado")
    for k, v in p.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{pid}", status_code=204)
def remover(pid: int, db: Session = Depends(get_db)):
    obj = db.query(Produto).filter(Produto.id == pid).first()
    if not obj:
        raise HTTPException(404, "Produto nao encontrado")
    db.delete(obj)
    db.commit()
    return None


@router.post("/{pid}/movimentar", response_model=ProdutoOut)
def movimentar(pid: int, m: MovimentacaoIn, db: Session = Depends(get_db)):
    obj = db.query(Produto).filter(Produto.id == pid).first()
    if not obj:
        raise HTTPException(404, "Produto nao encontrado")
    if m.tipo == "entrada":
        obj.estoque += m.quantidade
    elif m.tipo == "saida":
        if m.quantidade > obj.estoque:
            raise HTTPException(400, "Estoque insuficiente")
        obj.estoque -= m.quantidade
    else:
        obj.estoque = m.quantidade
    db.add(MovimentacaoEstoque(produto_id=pid, tipo=m.tipo, quantidade=m.quantidade, observacao=m.observacao))
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/{pid}/imagem")
async def upload_imagem(pid: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    obj = db.query(Produto).filter(Produto.id == pid).first()
    if not obj:
        raise HTTPException(404, "Produto nao encontrado")
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    ext = Path(file.filename or "").suffix.lower()
    if file.content_type not in allowed_types or ext not in allowed_extensions:
        raise HTTPException(415, "Formato de imagem invalido")
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > 5 * 1024 * 1024:
        raise HTTPException(413, "Imagem excede o limite de 5 MB")
    header = file.file.read(12)
    file.file.seek(0)
    valid_signature = (
        header.startswith(b"\xff\xd8\xff")
        or header.startswith(b"\x89PNG\r\n\x1a\n")
        or header.startswith(b"RIFF") and header[8:12] == b"WEBP"
    )
    if not valid_signature:
        raise HTTPException(415, "Conteudo da imagem invalido")
    upload_dir = Path(__file__).resolve().parents[3] / "data" / "images"
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f"produto_{pid}_{uuid.uuid4().hex}{ext}"
    dest = upload_dir / filename
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    obj.imagem_url = f"/data/images/{filename}"
    db.commit()
    db.refresh(obj)
    return {"imagem_url": obj.imagem_url}
@router.get("/estoque/baixo", response_model=List[ProdutoOut])
def estoque_baixo(db: Session = Depends(get_db)):
    items = db.query(Produto).all()
    return [p for p in items if p.estoque <= p.estoque_minimo]
