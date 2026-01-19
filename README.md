# PoC — Hub de Ofertas + Integrador + Produto + **Agente (API)**

Este projeto simula:
- Hub consultando integradores (adapters)
- Integrador normalizando o contrato do Hub
- Produto mock
- **Agente via API** recebendo texto (como uma pessoa da squad) e chamando tools via “MCP-like”

## Subir tudo
```bash
docker compose up --build
```

## URLs (Swagger)
- Hub: http://localhost:8000/docs
- Integrador: http://localhost:8002/docs
- Produto: http://localhost:8001/docs
- Agente: http://localhost:8010/docs

---

## 1) Testar o Hub (end-to-end)
```bash
curl -X POST http://localhost:8000/v1/ofertas/consultar \
  -H "Content-Type: application/json" \
  -d '{
    "idRequisicao": "req-2026-01-09-0001",
    "cliente": {
      "idCliente": "c-123",
      "documento": { "tipo": "CPF", "valor": "12345678901" }
    },
    "canal": { "nome": "APP", "idDispositivo": "iphone-xyz" },
    "contexto": {
      "localidade": "pt-BR",
      "valorSolicitado": 15000,
      "prazoSolicitadoMeses": 24,
      "renda": 8500,
      "perfilRisco": "MEDIO",
      "preferencias": { "priorizarMenorTaxa": true, "priorizarMenorParcela": false }
    }
  }'
```

---

## 2) Interagir com o Agente (como se fosse uma pessoa da squad)

### 2.1 Obter contrato do Hub
```bash
curl -X POST http://localhost:8010/chat \
  -H "Content-Type: application/json" \
  -d '{"idUsuario":"squad-a","mensagem":"Me mostre o contrato (OpenAPI) do Hub"}'
```

### 2.2 Gerar template do integrador (Produto Y)
```bash
curl -X POST http://localhost:8010/chat \
  -H "Content-Type: application/json" \
  -d '{"idUsuario":"squad-a","mensagem":"Gera o template do integrador do Produto Y"}'
```

### 2.3 Validar um exemplo de resposta
```bash
curl -X POST http://localhost:8010/chat \
  -H "Content-Type: application/json" \
  -d '{"mensagem":"Valida um exemplo de resposta no schema do Hub"}'
```

### 2.4 Listar ferramentas
```bash
curl http://localhost:8010/ferramentas
```

---

## Rodar testes
```bash
pytest -q
```

---

## Observação (PoC)
O agente é intencionalmente simples:
- Ele usa heurísticas pra decidir quais tools chamar
- E chama o `servidor_mcp_hub` (JSON-RPC via subprocess) por trás

Em produção, você trocaria isso por:
- um MCP server remoto “de verdade” (HTTP)
- e/ou um agente com LLM fazendo roteamento e validações mais ricas.
