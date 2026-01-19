from __future__ import annotations
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, List, Optional
import json
import re
import subprocess
import sys

app = FastAPI(title="Agente do Hub (PoC)", version="0.1.0")

class RequisicaoChat(BaseModel):
    idUsuario: Optional[str] = None
    mensagem: str

class RespostaChat(BaseModel):
    resposta: str
    acoesExecutadas: List[str] = []
    resultadosTools: List[Dict[str, Any]] = []

def _chamar_tool(metodo: str, params: Dict[str, Any], _id: int) -> Dict[str, Any]:
    req = {"jsonrpc":"2.0","id":_id,"method":metodo,"params":params}
    p = subprocess.run(
        [sys.executable, "-m", "servidor_mcp_hub.servidor"],
        input=(json.dumps(req, ensure_ascii=False) + "\n").encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=".",
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8") or "Falha ao executar servidor MCP")
    linhas = p.stdout.decode("utf-8").strip().splitlines()
    if not linhas:
        raise RuntimeError("Servidor MCP não retornou resposta")
    resp = json.loads(linhas[-1])
    if "error" in resp:
        raise RuntimeError(resp["error"].get("message", "Erro desconhecido"))
    return resp["result"]

def _extrair_nome_produto(mensagem: str) -> Optional[str]:
    m = re.search(r"produto\s*[-_]?\s*([a-zA-Z0-9]+)", mensagem, flags=re.IGNORECASE)
    if not m:
        return None
    sufixo = m.group(1).lower()
    return f"produto_{sufixo}"

@app.get("/ferramentas")
def ferramentas():
    return {
        "tools": ["tool.obter_contrato", "tool.validar_exemplo", "tool.gerar_template_integrador"],
        "exemplos": [
            "Me mostre o contrato do Hub",
            "Gera o template do integrador do Produto Y",
            "Valida um exemplo de resposta"
        ]
    }

@app.post("/chat", response_model=RespostaChat)
def chat(req: RequisicaoChat):
    msg = (req.mensagem or "").strip()
    if not msg:
        raise HTTPException(status_code=400, detail="mensagem é obrigatória")

    acoes: List[str] = []
    resultados: List[Dict[str, Any]] = []
    resposta: List[str] = []

    texto = msg.lower()

    quer_contrato = any(p in texto for p in ["contrato", "openapi", "schema", "especificação", "especificacao"])
    quer_template = any(p in texto for p in ["template", "integrador", "adapter", "adaptador", "criar", "gerar"])
    quer_validar = any(p in texto for p in ["validar", "validação", "validacao", "verificar"])

    try:
        if quer_contrato:
            result = _chamar_tool("tool.obter_contrato", {}, 1)
            acoes.append("tool.obter_contrato")
            resultados.append({"tool":"tool.obter_contrato","result":result})
            resposta.append("✅ Contrato do Hub obtido (OpenAPI).")

        if quer_template:
            nome = _extrair_nome_produto(msg) or "produto_novo"
            result = _chamar_tool("tool.gerar_template_integrador", {"nome": nome}, 2)
            acoes.append("tool.gerar_template_integrador")
            resultados.append({"tool":"tool.gerar_template_integrador","result":result})
            resposta.append(f"✅ Template gerado para **{nome}** em: `{result.get('caminho_criado')}`.")
            resposta.append("Próximos passos:")
            resposta.append("1) Implementar o fetch (HTTP) para a API do produto")
            resposta.append("2) Mapear para o contrato `OfertaHub`")
            resposta.append("3) Rodar `pytest -q` e testar no Hub")

        if quer_validar:
            exemplo = {
                "idRequisicao": "req-exemplo",
                "ofertas": [],
                "ranking": {"estrategia":"WEIGHTED_SCORE_V1","ordenacao":["scoreFinal desc"]},
                "avisos": []
            }
            result = _chamar_tool("tool.validar_exemplo", {"exemplo": exemplo}, 3)
            acoes.append("tool.validar_exemplo")
            resultados.append({"tool":"tool.validar_exemplo","result":result})
            resposta.append("✅ Exemplo validado com sucesso no schema do Hub.")

        if not (quer_contrato or quer_template or quer_validar):
            resposta.append("Me diga o que você quer fazer e eu executo as tools do Hub. Exemplos:")
            resposta.append('- "Me mostre o contrato do Hub"')
            resposta.append('- "Gera o template do integrador do Produto Y"')
            resposta.append('- "Valida um exemplo de resposta"')


        return RespostaChat(resposta="\n".join(resposta), acoesExecutadas=acoes, resultadosTools=resultados)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
