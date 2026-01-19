# Hub de Ofertas — Documentação Completa (Produção)

## 1. Objetivo
Criar uma camada de plataforma entre **canais** e **produtos de crédito**, reduzindo acoplamento e padronizando decisões.

---

## 2. Arquitetura Lógica
- Fan-out para integradores
- Normalização no Hub
- Ranking centralizado
- Resiliência por integrador

---

## 3. Integração de Produtos

### Responsabilidade do Produto
- Elegibilidade
- Precificação
- Limites
- Regras internas

### Responsabilidade do Hub
- Orquestração
- Normalização
- Ranking
- Governança

---

## 4. Fluxo de Onboarding (Produção)
1. Squad usa o Agente
2. Template de integrador é gerado
3. Produto implementa mapping
4. Testes de contrato
5. Registro no catálogo
6. Feature flag por canal

---

## 5. Pontos de Atenção (Produção)

### 5.1 Contrato é soberano
- Breaking changes **não são permitidos**
- Versionamento obrigatório (v1, v2)

### 5.2 Latência
- Fan-out aumenta P95
- Definir timeout por integrador
- Aplicar circuit breaker

### 5.3 Falhas parciais
- Hub deve responder mesmo com integrador indisponível
- Falha ≠ erro global

### 5.4 Custo (FinOps)
- Custo por chamada
- Custo por oferta retornada
- Evitar chamadas desnecessárias

### 5.5 Observabilidade
- Métricas por integrador
- Tracing fim-a-fim
- Logs com correlationId

---

## 6. Trade-offs Arquiteturais

### Hub vs Produto
| Centralizar no Hub | Delegar ao Produto |
|-------------------|-------------------|
| Ranking           | Elegibilidade     |
| Ordenação         | Precificação      |
| Governança        | Regras de negócio |

### Adapter por Produto
✅ Mais isolamento  
❌ Mais serviços

### Agente (MCP)
✅ Onboarding rápido  
❌ Curva inicial

---

## 7. Segurança
- Auth por integrador
- Secrets isolados
- Rate limit por canal

---

## 8. Boas Práticas
- Integrador simples
- Sem cache no adapter
- Cache somente no Hub
- Idempotência por requestId

---

## 9. Anti‑padrões
❌ Hub conhecer regra de produto  
❌ Canal chamar produto direto  
❌ Adapter aplicar ranking  

---

## 10. Evolução Recomendada
- Catálogo dinâmico
- Feature flags
- LLM no Agente
- Métricas de decisão

---

## 11. Conclusão
O Hub de Ofertas é uma **plataforma de decisão**, não apenas uma API.

> Padronizar decisões hoje evita caos amanhã.
