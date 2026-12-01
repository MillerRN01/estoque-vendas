from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
import shutil
from pathlib import Path
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from src.database import get_db
from src.models.entities import Produto, MovimentacaoEstoque

router = APIRouter(prefix="/produtos", tags=["produtos"])


class ProdutoIn(BaseModel):
    nome: str
    sku: str
    categoria: str = ""
    preco: float = 0.0
    custo: float = 0.0
    estoque: int = 0
    estoque_minimo: int = 0
    validade: str = ""
    embalagem_qtd: int = 1
    imagem_url: str = ""


class ProdutoOut(ProdutoIn):
    id: int
    created_at: Optional[datetime] = None


class MovimentacaoIn(BaseModel):
    tipo: str  # entrada / saida / ajuste
    quantidade: int
    observacao: str = ""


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
    upload_dir = Path(__file__).resolve().parents[3] / "data" / "images"
    upload_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(file.filename).suffix
    dest = upload_dir / f"produto_{pid}{ext}"
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    obj.imagem_url = f"/data/images/produto_{pid}{ext}"
    db.commit()
    db.refresh(obj)
    return {"imagem_url": obj.imagem_url}
def estoque_baixo(db: Session = Depends(get_db)):
    items = db.query(Produto).all()
    return [p for p in items if p.estoque <= p.estoque_minimo]
