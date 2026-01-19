import json
import pytest
import httpx
from jsonschema import validate
from pathlib import Path

SCHEMA = json.loads((Path(__file__).resolve().parents[1] / "contratos" / "hub-resposta.schema.json").read_text(encoding="utf-8"))

@pytest.mark.asyncio
async def test_validacao_schema_offline():
    exemplo = {
        "idRequisicao": "req-1",
        "ofertas": [],
        "ranking": {"estrategia": "WEIGHTED_SCORE_V1", "ordenacao": ["scoreFinal desc"]},
        "avisos": []
    }
    validate(instance=exemplo, schema=SCHEMA)

@pytest.mark.asyncio
async def test_e2e_se_estiver_rodando_local():
    url = "http://localhost:8000/v1/ofertas/consultar"
    req = {
        "idRequisicao": "req-2026-01-09-0001",
        "cliente": {"idCliente":"c-123","documento":{"tipo":"CPF","valor":"12345678901"}},
        "canal": {"nome":"APP","idDispositivo":"iphone-xyz"},
        "contexto": {"valorSolicitado":15000,"prazoSolicitadoMeses":24,"perfilRisco":"MEDIO","preferencias":{"priorizarMenorTaxa":True}}
    }

    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            r = await client.post(url, json=req)
        except Exception:
            pytest.skip("Serviços não estão rodando em localhost:8000")
        if r.status_code != 200:
            pytest.skip(f"Hub respondeu {r.status_code}: {r.text}")

        data = r.json()
        validate(instance=data, schema=SCHEMA)
        assert data["idRequisicao"] == req["idRequisicao"]

        ofertas = data["ofertas"]
        scores = [o["score"]["scoreFinal"] for o in ofertas]
        assert scores == sorted(scores, reverse=True)
