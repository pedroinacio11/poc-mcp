from __future__ import annotations
from fastapi import FastAPI
import httpx
from typing import List
from comum.modelos import RequisicaoConsultaOfertas, OfertaHub, ReferenciaProduto, Financeiro, Precificacao, Tarifa, Elegibilidade, Score, DetalhamentoScore
from .configuracoes import config

app = FastAPI(title="Integrador Produto X (PoC)", version="0.1.0")

@app.post("/interno/integradores/produto-x/ofertas", response_model=list[OfertaHub])
async def consultar_ofertas_integrador(req: RequisicaoConsultaOfertas):
    cpf = req.cliente.documento.valor
    valor = req.contexto.valorSolicitado

    async with httpx.AsyncClient(timeout=2.0) as client:
        r = await client.get(f"{config.url_base_produto}/ofertas", params={"cpf": cpf, "valor": valor})
        r.raise_for_status()
        payload = r.json()

    ofertas: List[OfertaHub] = []
    for item in payload.get("itens", []):
        status = "ELEGIVEL" if item.get("elegivel") else "INELEGIVEL"

        valor_req = float(req.contexto.valorSolicitado or item["valorMaximo"])
        valor_final = min(valor_req, float(item["valorMaximo"]))

        ofertas.append(OfertaHub(
            idOfertaHub=f"{config.provedor}:{item['id']}",
            produto=ReferenciaProduto(codigoProduto=config.codigo_produto, provedor=config.provedor),
            tipo="EMPRESTIMO_PESSOAL",
            financeiro=Financeiro(valor=round(valor_final, 2), prazoMeses=int(item["prazo"]), parcela=float(item["parcela"]), moeda="BRL"),
            precificacao=Precificacao(
                taxaMensal=float(item["taxaMensal"]),
                aprAnual=float(item.get("aprAnual", float(item["taxaMensal"]) * 12)),
                cetAnual=float(item.get("cetAnual", float(item["taxaMensal"]) * 12 * 1.15)),
            ),
            tarifas=[Tarifa(codigo="IOF", valor=round(valor_final * 0.006, 2))],
            elegibilidade=Elegibilidade(status=status, motivos=[] if status == "ELEGIVEL" else ["Produto marcou como inelegível"]),
            tags=["APROVACAO_RAPIDA", "SEM_GARANTIA"],
            score=Score(scoreFinal=0.0, detalhamento=DetalhamentoScore()),
        ))

    return ofertas
