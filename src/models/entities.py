from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from src.database import Base


class Produto(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    sku = Column(String, unique=True, index=True)
    categoria = Column(String, default="")
    preco = Column(Float, default=0.0)
    custo = Column(Float, default=0.0)
    estoque = Column(Integer, default=0)
    estoque_minimo = Column(Integer, default=0)
    validade = Column(String, default="")
    embalagem_qtd = Column(Integer, default=1)
    imagem_url = Column(String, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Venda(Base):
    __tablename__ = "vendas"
    id = Column(Integer, primary_key=True, index=True)
    data = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    cliente = Column(String, default="anonimo")
    total = Column(Float, default=0.0)
    itens = relationship("ItemVenda", back_populates="venda", cascade="all, delete-orphan")


class ItemVenda(Base):
    __tablename__ = "itens_venda"
    id = Column(Integer, primary_key=True, index=True)
    venda_id = Column(Integer, ForeignKey("vendas.id"))
    produto_id = Column(Integer, ForeignKey("produtos.id"))
    quantidade = Column(Integer, default=1)
    preco_unit = Column(Float, default=0.0)
    venda = relationship("Venda", back_populates="itens")
    produto = relationship("Produto")


class MovimentacaoEstoque(Base):
    __tablename__ = "movimentacoes_estoque"
    id = Column(Integer, primary_key=True, index=True)
    produto_id = Column(Integer, ForeignKey("produtos.id"))
    tipo = Column(String)  # entrada / saida / ajuste
    quantidade = Column(Integer, default=0)
    data = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    observacao = Column(String, default="")
