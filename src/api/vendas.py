from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

from src.database import get_db
from src.models.entities import Venda, ItemVenda, Produto, MovimentacaoEstoque

router = APIRouter(prefix="/vendas", tags=["vendas"])


class ItemIn(BaseModel):
    produto_id: int = Field(gt=0)
    quantidade: int = Field(gt=0)
    preco_unit: Optional[float] = Field(default=None, ge=0)


class VendaIn(BaseModel):
    cliente: str = Field(default="anonimo", max_length=120)
    itens: List[ItemIn] = Field(min_length=1)


class ItemOut(BaseModel):
    produto_id: int
    quantidade: int
    preco_unit: float
    produto_nome: Optional[str] = None


class VendaOut(BaseModel):
    id: int
    data: Optional[datetime] = None
    cliente: str
    total: float
    itens: List[ItemOut]


@router.get("/", response_model=List[VendaOut])
def listar(db: Session = Depends(get_db)):
    vendas = db.query(Venda).order_by(Venda.data.desc()).all()
    out = []
    for v in vendas:
        itens = []
        for i in v.itens:
            itens.append(ItemOut(produto_id=i.produto_id, quantidade=i.quantidade, preco_unit=i.preco_unit, produto_nome=i.produto.nome if i.produto else None))
        out.append(VendaOut(id=v.id, data=v.data, cliente=v.cliente, total=v.total, itens=itens))
    return out


@router.post("/", response_model=VendaOut, status_code=201)
def criar(v: VendaIn, db: Session = Depends(get_db)):
    total = 0.0
    try:
        venda = Venda(cliente=v.cliente)
        db.add(venda)
        db.flush()
        for it in v.itens:
            prod = db.query(Produto).filter(Produto.id == it.produto_id).first()
            if not prod:
                raise HTTPException(404, f"Produto {it.produto_id} nao encontrado")
            if it.quantidade > prod.estoque:
                raise HTTPException(400, f"Estoque insuficiente para {prod.nome}")
            preco = prod.preco
            item = ItemVenda(venda_id=venda.id, produto_id=prod.id, quantidade=it.quantidade, preco_unit=preco)
            db.add(item)
            prod.estoque -= it.quantidade
            db.add(MovimentacaoEstoque(produto_id=prod.id, tipo="saida", quantidade=-it.quantidade, observacao=f"venda #{venda.id}"))
            total += it.quantidade * preco
        venda.total = total
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(venda)
    itens_out = [ItemOut(produto_id=i.produto_id, quantidade=i.quantidade, preco_unit=i.preco_unit, produto_nome=i.produto.nome if i.produto else None) for i in venda.itens]
    return VendaOut(id=venda.id, data=venda.data, cliente=venda.cliente, total=venda.total, itens=itens_out)


@router.get("/previsao/{produto_id}")
def previsao(produto_id: int, dias: int = 30, db: Session = Depends(get_db)):
    prod = db.query(Produto).filter(Produto.id == produto_id).first()
    if not prod:
        raise HTTPException(404, "Produto nao encontrado")
    itens = db.query(ItemVenda).filter(ItemVenda.produto_id == produto_id).all()
    total_qtd = sum(i.quantidade for i in itens)
    # media simples por venda
    vendas_ids = {i.venda_id for i in itens}
    n_vendas = len(vendas_ids) or 1
    media_por_venda = total_qtd / n_vendas
    # previsao = media_por_venda * (dias/7) (heuristica)
    prev = media_por_venda * (dias / 7.0)
    return {
        "produto_id": produto_id,
        "nome": prod.nome,
        "historico_unidades": total_qtd,
        "vendas_consideradas": n_vendas,
        "previsao_proximos_dias": round(prev, 2),
        "estoque_atual": prod.estoque,
        "sugestao_reposicao": max(0, round(prev - prod.estoque)),
    }
@router.get("/relatorio/vendas-por-mes")
def vendas_por_mes(db: Session = Depends(get_db)):
    from collections import defaultdict
    vendas = db.query(Venda).all()
    agg = defaultdict(float)
    for v in vendas:
        key = v.data.strftime("%Y-%m") if v.data else "sem-data"
        agg[key] += v.total
    return [{"mes": k, "total": round(val, 2)} for k, val in sorted(agg.items())]


@router.get("/relatorio/top-produtos")
def top_produtos(limit: int = 5, db: Session = Depends(get_db)):
    from collections import defaultdict
    agg = defaultdict(lambda: {"nome": "", "qtd": 0, "total": 0.0})
    for item in db.query(ItemVenda).all():
        p = item.produto
        nome = p.nome if p else f"Produto {item.produto_id}"
        agg[item.produto_id]["nome"] = nome
        agg[item.produto_id]["qtd"] += item.quantidade
        agg[item.produto_id]["total"] += item.quantidade * item.preco_unit
    result = sorted(agg.values(), key=lambda x: x["total"], reverse=True)[:limit]
    return [{"nome": r["nome"], "quantidade": r["qtd"], "total": round(r["total"], 2)} for r in result]


@router.get("/relatorio/por-categoria")
def por_categoria(db: Session = Depends(get_db)):
    from collections import defaultdict
    agg = defaultdict(float)
    for item in db.query(ItemVenda).all():
        p = item.produto
        cat = p.categoria if p else "sem-categoria"
        agg[cat] += item.quantidade * item.preco_unit
    return [{"categoria": k, "total": round(v, 2)} for k, v in sorted(agg.items(), key=lambda x: x[1], reverse=True)]
@router.get("/relatorio/resumo")
def resumo(db: Session = Depends(get_db)):
    vendas = db.query(Venda).all()
    total_vendas = sum(v.total for v in vendas)
    produtos = db.query(Produto).all()
    valor_estoque = sum(p.estoque * p.custo for p in produtos)
    return {
        "total_vendas": round(total_vendas, 2),
        "quantidade_vendas": len(vendas),
        "valor_estoque_custo": round(valor_estoque, 2),
        "produtos_cadastrados": len(produtos),
        "produtos_baixo_estoque": len([p for p in produtos if p.estoque <= p.estoque_minimo]),
    }
