from __future__ import annotations
"""Servidor mini "MCP-like" (PoC)

Ferramentas (JSON-RPC 2.0 no STDIN/STDOUT):
- tool.obter_contrato
- tool.validar_exemplo
- tool.gerar_template_integrador
"""
import sys, json
from pathlib import Path
from jsonschema import validate

RAIZ = Path(__file__).resolve().parents[1]
CONTRATO = (RAIZ / "contratos" / "hub-openapi.yaml").read_text(encoding="utf-8")
SCHEMA = json.loads((RAIZ / "contratos" / "hub-resposta.schema.json").read_text(encoding="utf-8"))

def responder(_id, resultado=None, erro=None):
    msg = {"jsonrpc": "2.0", "id": _id}
    if erro:
        msg["error"] = erro
    else:
        msg["result"] = resultado
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()

def tool_obter_contrato(params):
    return {"openapi_yaml": CONTRATO}

def tool_validar_exemplo(params):
    exemplo = params.get("exemplo")
    if exemplo is None:
        raise ValueError("params.exemplo é obrigatório")
    validate(instance=exemplo, schema=SCHEMA)
    return {"valido": True}

def tool_gerar_template_integrador(params):
    nome = params.get("nome")
    if not nome:
        raise ValueError("params.nome é obrigatório")

    pasta = RAIZ / f"integrador_{nome}"
    pasta.mkdir(exist_ok=True)
    (pasta / "__init__.py").write_text("", encoding="utf-8")
    (pasta / "README.md").write_text(f"# Integrador {nome}\n\nTemplate gerado automaticamente.\n", encoding="utf-8")
    return {"caminho_criado": str(pasta)}

TOOLS = {
    "tool.obter_contrato": tool_obter_contrato,
    "tool.validar_exemplo": tool_validar_exemplo,
    "tool.gerar_template_integrador": tool_gerar_template_integrador,
}

def main():
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            req = json.loads(linha)
            metodo = req.get("method")
            _id = req.get("id")
            params = req.get("params") or {}
            if metodo not in TOOLS:
                responder(_id, erro={"code": -32601, "message": "Método não encontrado"})
                continue
            resultado = TOOLS[metodo](params)
            responder(_id, resultado=resultado)
        except Exception as e:
            _id = None
            try:
                _id = json.loads(linha).get("id")
            except Exception:
                pass
            responder(_id, erro={"code": -32000, "message": str(e)})

if __name__ == "__main__":
    main()
