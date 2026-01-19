from __future__ import annotations
from fastapi import FastAPI
import asyncio
import httpx
from typing import List
from comum.modelos import RequisicaoConsultaOfertas, RespostaConsultaOfertas, OfertaHub, MetadadosRanking
from comum.ranking import aplicar_score_e_ordenar
from .configuracoes import config

app = FastAPI(title="Hub de Ofertas (PoC)", version="1.0.0")

async def chamar_integrador(url: str, req: RequisicaoConsultaOfertas) -> List[OfertaHub]:
    async with httpx.AsyncClient(timeout=config.timeout_requisicao_segundos) as client:
        r = await client.post(url, json=req.model_dump())
        r.raise_for_status()
        return [OfertaHub.model_validate(o) for o in r.json()]

@app.post("/v1/ofertas/consultar", response_model=RespostaConsultaOfertas)
async def consultar_ofertas(req: RequisicaoConsultaOfertas):
    urls = [config.url_integrador_produto_x]
    tarefas = [chamar_integrador(u, req) for u in urls]
    resultados = await asyncio.gather(*tarefas, return_exceptions=True)

    ofertas: List[OfertaHub] = []
    avisos: List[str] = []
    for res in resultados:
        if isinstance(res, Exception):
            avisos.append(f"Integrador falhou: {type(res).__name__}")
        else:
            ofertas.extend(res)

    ordenadas = aplicar_score_e_ordenar(ofertas, req)

    return RespostaConsultaOfertas(
        idRequisicao=req.idRequisicao,
        ofertas=ordenadas,
        ranking=MetadadosRanking(estrategia="WEIGHTED_SCORE_V1", ordenacao=["scoreFinal desc"]),
        avisos=avisos,
    )
