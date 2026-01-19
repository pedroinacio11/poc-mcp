from __future__ import annotations
from typing import List, Optional, Literal
from pydantic import BaseModel, Field

TipoDocumento = Literal["CPF", "CNPJ"]
NomeCanal = Literal["APP", "WEB", "AGENCIA", "CALLCENTER", "API"]
PerfilRisco = Literal["BAIXO", "MEDIO", "ALTO"]
TipoOferta = Literal["EMPRESTIMO_PESSOAL", "PARCELADO_CARTAO", "HOME_EQUITY", "FINANCIAMENTO_AUTO"]
StatusElegibilidade = Literal["ELEGIVEL", "INELEGIVEL", "CONDICIONAL"]

class Documento(BaseModel):
    tipo: TipoDocumento
    valor: str

class Cliente(BaseModel):
    idCliente: str
    documento: Documento

class Canal(BaseModel):
    nome: NomeCanal
    idDispositivo: Optional[str] = None

class Preferencias(BaseModel):
    priorizarMenorTaxa: bool = True
    priorizarMenorParcela: bool = False

class Contexto(BaseModel):
    localidade: str = "pt-BR"
    valorSolicitado: Optional[float] = None
    prazoSolicitadoMeses: Optional[int] = None
    renda: Optional[float] = None
    perfilRisco: Optional[PerfilRisco] = None
    preferencias: Preferencias = Field(default_factory=Preferencias)

class RequisicaoConsultaOfertas(BaseModel):
    idRequisicao: str
    cliente: Cliente
    canal: Canal
    contexto: Contexto

class ReferenciaProduto(BaseModel):
    codigoProduto: str
    provedor: str

class Financeiro(BaseModel):
    valor: float
    prazoMeses: int
    parcela: float
    moeda: str = "BRL"

class Precificacao(BaseModel):
    taxaMensal: float
    aprAnual: float
    cetAnual: float

class Tarifa(BaseModel):
    codigo: str
    valor: float

class Elegibilidade(BaseModel):
    status: StatusElegibilidade
    motivos: List[str] = Field(default_factory=list)

class DetalhamentoScore(BaseModel):
    scorePreco: float = 0
    scoreParcela: float = 0
    scorePrazo: float = 0
    scoreRisco: float = 0

class Score(BaseModel):
    scoreFinal: float
    detalhamento: DetalhamentoScore

class OfertaHub(BaseModel):
    idOfertaHub: str
    produto: ReferenciaProduto
    tipo: TipoOferta
    financeiro: Financeiro
    precificacao: Precificacao
    tarifas: List[Tarifa] = Field(default_factory=list)
    elegibilidade: Elegibilidade
    tags: List[str] = Field(default_factory=list)
    score: Score

class MetadadosRanking(BaseModel):
    estrategia: str
    ordenacao: List[str]

class RespostaConsultaOfertas(BaseModel):
    idRequisicao: str
    ofertas: List[OfertaHub]
    ranking: MetadadosRanking
    avisos: List[str] = Field(default_factory=list)
