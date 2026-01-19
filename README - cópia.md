# Hub de Ofertas — Plataforma

## Visão rápida
Plataforma para **orquestrar ofertas de crédito**, integrando múltiplos produtos por meio de adapters e expondo um contrato único para canais.

## Componentes
- **Hub**: orquestra, ranqueia e responde
- **Integradores (Adapters)**: conectam produtos
- **Agente**: automação e onboarding via texto
- **Servidor MCP**: ferramentas do Hub

## Como começar
1. Suba o ambiente (Docker)
2. Consulte ofertas via `/v1/ofertas/consultar`
3. Use o Agente para gerar novos integradores

## Para squads
- Não falamos com o Hub → falamos com o **Agente**
- Não mudamos o Hub → criamos **adapters**

## Documentação
- `DOCUMENTACAO_COMPLETA.md`
- `VERSAO_EXECUTIVA.md`

## Princípio central
> O Hub decide **como** mostrar ofertas.  
> O Produto decide **se** pode ofertar.
