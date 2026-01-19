from __future__ import annotations
from typing import List
from .modelos import OfertaHub, RequisicaoConsultaOfertas

def _clamp(x: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, x))

def _score_menor_melhor(valor: float, melhor: float, pior: float) -> float:
    if pior <= melhor:
        return 50.0
    t = (valor - melhor) / (pior - melhor)
    return _clamp(100.0 * (1.0 - t))

def aplicar_score_e_ordenar(ofertas: List[OfertaHub], req: RequisicaoConsultaOfertas) -> List[OfertaHub]:
    elegiveis = [o for o in ofertas if o.elegibilidade.status != "INELEGIVEL"]
    if not elegiveis:
        return []

    taxas = [o.precificacao.taxaMensal for o in elegiveis]
    parcelas = [o.financeiro.parcela for o in elegiveis]
    prazos = [o.financeiro.prazoMeses for o in elegiveis]

    melhor_taxa, pior_taxa = min(taxas), max(taxas)
    melhor_parcela, pior_parcela = min(parcelas), max(parcelas)

    prefs = req.contexto.preferencias
    prioriza_taxa = bool(prefs.priorizarMenorTaxa)
    w_preco, w_parcela, w_prazo, w_risco = (0.50, 0.25, 0.15, 0.10) if prioriza_taxa else (0.30, 0.40, 0.20, 0.10)

    prazo_solicitado = req.contexto.prazoSolicitadoMeses
    perfil_risco = req.contexto.perfilRisco or "MEDIO"

    for o in elegiveis:
        score_preco = _score_menor_melhor(o.precificacao.taxaMensal, melhor_taxa, pior_taxa)
        score_parcela = _score_menor_melhor(o.financeiro.parcela, melhor_parcela, pior_parcela)

        if prazo_solicitado is None:
            score_prazo = 70.0
        else:
            dist = abs(o.financeiro.prazoMeses - prazo_solicitado)
            maxdist = max(abs(p - prazo_solicitado) for p in prazos) or 1
            score_prazo = _clamp(100.0 * (1.0 - (dist / maxdist)))

        score_risco = 95.0 if perfil_risco == "BAIXO" else 80.0 if perfil_risco == "MEDIO" else 55.0

        final = 100.0 * (w_preco * (score_preco/100.0) + w_parcela * (score_parcela/100.0) + w_prazo * (score_prazo/100.0) + w_risco * (score_risco/100.0))

        o.score.detalhamento.scorePreco = round(score_preco, 2)
        o.score.detalhamento.scoreParcela = round(score_parcela, 2)
        o.score.detalhamento.scorePrazo = round(score_prazo, 2)
        o.score.detalhamento.scoreRisco = round(score_risco, 2)
        o.score.scoreFinal = round(final, 2)

    elegiveis.sort(key=lambda x: x.score.scoreFinal, reverse=True)
    return elegiveis
