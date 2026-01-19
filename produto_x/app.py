from __future__ import annotations
from fastapi import FastAPI, Query
from typing import Optional
import random

app = FastAPI(title="Produto X - API de Ofertas (PoC)", version="0.1.0")

@app.get("/ofertas")
def consultar_ofertas(cpf: str = Query(..., min_length=11, max_length=14), valor: Optional[float] = None):
    seed = int(cpf[-2:]) if cpf[-2:].isdigit() else 42
    rnd = random.Random(seed)

    valor_base = valor or rnd.choice([8000, 12000, 15000, 20000])
    itens = []
    for i in range(4):
        prazo = rnd.choice([12, 18, 24, 36])
        taxa_mensal = rnd.uniform(0.017, 0.029)
        elegivel = rnd.random() > 0.15
        valor_max = valor_base * rnd.uniform(0.9, 1.2)

        parcela = (valor_base * (1 + taxa_mensal * prazo)) / prazo
        cet_anual = taxa_mensal * 12 * rnd.uniform(1.05, 1.20)
        apr_anual = taxa_mensal * 12 * rnd.uniform(0.95, 1.10)

        itens.append({
            "id": f"oferta-{seed}-{i}",
            "valorMaximo": round(valor_max, 2),
            "prazo": prazo,
            "taxaMensal": round(taxa_mensal, 4),
            "parcela": round(parcela, 2),
            "elegivel": elegivel,
            "cetAnual": round(cet_anual, 4),
            "aprAnual": round(apr_anual, 4)
        })

    return {"itens": itens}
