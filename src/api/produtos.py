from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
import shutil
from pathlib import Path
import uuid
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from datetime import datetime

from src.database import get_db
from src.models.entities import Produto, MovimentacaoEstoque, ItemVenda

router = APIRouter(prefix="/produtos", tags=["produtos"])

IMAGES_DIR = Path(__file__).resolve().parents[2] / "data" / "images"


def _remove_imagem_local(imagem_url: str) -> None:
    """Remove do disco apenas arquivos gerenciados pelo upload local."""
    if not imagem_url or not imagem_url.startswith("/data/images/"):
        return
    nome = Path(imagem_url).name
    destino = IMAGES_DIR / nome
    try:
        if destino.is_file() and destino.parent.resolve() == IMAGES_DIR.resolve():
            destino.unlink()
    except OSError:
        pass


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
    tipo: Literal["entrada", "saida", "ajuste"]
    quantidade: int = Field(ge=0)
    observacao: str = Field(default="", max_length=300)


class MovimentacaoOut(BaseModel):
    id: int
    produto_id: int
    tipo: str
    quantidade: int
    data: Optional[datetime] = None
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
    conflito = (
        db.query(Produto)
        .filter(Produto.sku == p.sku, Produto.id != pid)
        .first()
    )
    if conflito:
        raise HTTPException(400, "SKU ja existe")
    antigo = {"imagem_url": obj.imagem_url}
    estoque_anterior = obj.estoque
    dados = p.model_dump()
    # PUT e substituicao completa, mas nao apaga a imagem se o campo vier vazio.
    if not dados.get("imagem_url"):
        dados["imagem_url"] = obj.imagem_url
    for k, v in dados.items():
        setattr(obj, k, v)
    if obj.estoque != estoque_anterior:
        db.add(MovimentacaoEstoque(
            produto_id=pid,
            tipo="ajuste",
            quantidade=obj.estoque - estoque_anterior,
            observacao=f"ajuste de {estoque_anterior} para {obj.estoque} (edicao de cadastro)",
        ))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "SKU ja existe")
    if antigo.get("imagem_url") and antigo["imagem_url"] != obj.imagem_url:
        _remove_imagem_local(antigo["imagem_url"])
    db.refresh(obj)
    return obj


@router.delete("/{pid}", status_code=204)
def remover(pid: int, db: Session = Depends(get_db)):
    obj = db.query(Produto).filter(Produto.id == pid).first()
    if not obj:
        raise HTTPException(404, "Produto nao encontrado")
    if db.query(ItemVenda).filter(ItemVenda.produto_id == pid).first():
        raise HTTPException(409, "Produto possui vendas registradas e nao pode ser removido")
    imagem = obj.imagem_url
    db.query(MovimentacaoEstoque).filter(MovimentacaoEstoque.produto_id == pid).delete()
    db.delete(obj)
    db.commit()
    _remove_imagem_local(imagem)
    return None


@router.post("/{pid}/movimentar", response_model=ProdutoOut)
def movimentar(pid: int, m: MovimentacaoIn, db: Session = Depends(get_db)):
    obj = db.query(Produto).filter(Produto.id == pid).first()
    if not obj:
        raise HTTPException(404, "Produto nao encontrado")
    if m.tipo in ("entrada", "saida") and m.quantidade <= 0:
        raise HTTPException(422, "Quantidade deve ser maior que zero")
    observacao = m.observacao
    if m.tipo == "entrada":
        obj.estoque += m.quantidade
        quantidade_hist = m.quantidade
    elif m.tipo == "saida":
        if m.quantidade > obj.estoque:
            raise HTTPException(400, "Estoque insuficiente")
        obj.estoque -= m.quantidade
        quantidade_hist = -m.quantidade
    else:
        anterior = obj.estoque
        obj.estoque = m.quantidade
        quantidade_hist = m.quantidade - anterior
        if not observacao:
            observacao = f"ajuste de {anterior} para {m.quantidade}"
    db.add(MovimentacaoEstoque(produto_id=pid, tipo=m.tipo, quantidade=quantidade_hist, observacao=observacao))
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/{pid}/movimentacoes", response_model=List[MovimentacaoOut])
def listar_movimentacoes(pid: int, db: Session = Depends(get_db)):
    if not db.query(Produto).filter(Produto.id == pid).first():
        raise HTTPException(404, "Produto nao encontrado")
    return (
        db.query(MovimentacaoEstoque)
        .filter(MovimentacaoEstoque.produto_id == pid)
        .order_by(MovimentacaoEstoque.data.desc(), MovimentacaoEstoque.id.desc())
        .all()
    )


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
    upload_dir = IMAGES_DIR
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f"produto_{pid}_{uuid.uuid4().hex}{ext}"
    dest = upload_dir / filename
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    antiga = obj.imagem_url
    obj.imagem_url = f"/data/images/{filename}"
    db.commit()
    db.refresh(obj)
    if antiga and antiga != obj.imagem_url:
        _remove_imagem_local(antiga)
    return {"imagem_url": obj.imagem_url}
@router.get("/estoque/baixo", response_model=List[ProdutoOut])
def estoque_baixo(db: Session = Depends(get_db)):
    items = db.query(Produto).all()
    return [p for p in items if p.estoque <= p.estoque_minimo]
