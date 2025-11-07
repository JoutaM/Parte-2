# models.py
from dataclasses import dataclass
from datetime import datetime
from typing import List


@dataclass
class Cliente:
    id: int
    nome: str
    email: str
    telefone: str


@dataclass
class ItemPedido:
    produto: str
    quantidade: int
    preco_unit: float

    @property
    def subtotal(self) -> float:
        return self.quantidade * self.preco_unit


@dataclass
class Pedido:
    id: int
    cliente_id: int
    data: str  # ISO date string
    total: float
    items: List[ItemPedido] | None = None
