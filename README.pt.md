# estoque-pipeline

Pipeline semanal de decisão de estoque para uma varejista de moda omnichannel de pequeno porte, construído com Claude Code.

**English:** [README.md](README.md)

## Contexto

Esta é uma versão generalizada de um sistema em produção, que roda toda semana em uma varejista de moda real no Brasil. A marca usada aqui ("Aurora") é fictícia e todos os dados são sintéticos, mas as regras de negócio, a estrutura de módulos e a suíte de testes são as reais. O sistema substituiu a rotina manual de varrer a exportação completa do ERP no olho.

## O que ele faz

Entra o CSV de estoque total exportado do ERP. Sai uma planilha xlsx de 5 abas (`SUMARIO`, `REPOSICAO`, `TRANSFERENCIA`, `SALDAO`, `ALERTAS`) e um briefing em markdown com candidatos priorizados para três alavancas:

| Alavanca | Pergunta que responde | Regra central |
|---|---|---|
| Reposição | O que a produção deve fazer mais? | SKU vigente ou permanente com estoque total no limite por tipo ou abaixo dele, com 2+ tamanhos faltando na grade, ou item permanente abaixo de multiplicador × limite. Permanentes vêm primeiro no ranking. |
| Transferência | O que deve sair do e-commerce para a loja? | Regra binária: loja com 0 de um tamanho e ecom com 2+, move 1, mantém pelo menos 1 no ecom. Regra de reforço: loja com 1 e ecom com 4+, move 1. |
| Saldão | Que estoque antigo precisa de decisão? | SKUs de coleção antiga divididos em saudável, atenção (15+ dias sem venda) e descontinuar (mais de 60 dias sem venda, ou 2 tamanhos ou menos restantes na grade), ordenados por valor parado. |

Também sinaliza alertas de qualidade de dados: estoque negativo e itens com estoque mas sem nenhuma venda registrada.

## Como funciona

```
CSV do ERP ──> loader ──> categorize ──> metrics ──> alavancas ──> outputs ──> xlsx + briefing
```

- `loader.py` lê a exportação de estoque total do ERP (latin-1, separada por `;`) e expande as colunas de slot por tamanho (`ES1`..`ES48`) em um dict de tamanhos por linha, usando o mapa de grade de cada produto.
- `categorize.py` marca cada linha com categoria de coleção (`VIGENTE`, `PERMANENTE`, `ANTIGA`) e escopo de filial (`LOJA`, `ECOM`, `MATRIZ`, `IGNORADO`). Permanente tem prioridade sobre coleção: peça permanente nunca vira antiga.
- `metrics.py` agrega em uma linha por produto+cor (e por produto+cor+tamanho), calculando estoque por canal, cobertura de grade, dias sem venda e valor parado em coleção antiga.
- `alavancas.py` aplica as regras das três alavancas e as checagens de alerta, devolvendo listas de candidatos já ranqueadas.
- `outputs.py` escreve a planilha de 5 abas e o briefing em markdown.
- `rotina_estoque.py` é o orquestrador que liga tudo a partir da linha de comando.

A configuração vive em um bloco yaml dentro de um arquivo markdown ([config.example.md](config.example.md)). O arquivo fica legível para humanos e agentes: a prosa explica cada parâmetro, e o pipeline lê apenas o bloco yaml.

## Glossário

O código mantém os termos de domínio em pt-BR de propósito, porque nasceu em produção no Brasil com o vocabulário que o time realmente usa. O [README.md](README.md) em inglês traz a tabela de glossário (alavancas, saldão, reposição, filial, grade) para leitores internacionais.

## Começo rápido

```
pip install -r requirements.txt
python src/rotina_estoque.py tests/fixtures/sample_estoque_total.csv --config config.example.md --output-dir out/ --data-execucao 2026-06-10
```

Isso escreve `2026-06-10-rotina.xlsx` e `2026-06-10-rotina.md` em `out/` (ignorado pelo git), a partir da fixture sintética: 5 candidatos a reposição, 5 transferências sugeridas, 4 SKUs antigos classificados para saldão, 3 alertas.

Para rodar a suíte de testes:

```
python -m pytest tests/
```

São 75 testes passando, cobrindo o loader, a categorização, as métricas, as três alavancas, o parsing de config, os outputs e o orquestrador de ponta a ponta.

## Notas de design

- **Decisões, não dashboards.** A saída é uma lista de decisões priorizada com ação sugerida por seção, não um gráfico para interpretar. A pergunta da semana é "o que eu faço segunda de manhã", e o briefing responde exatamente isso.
- **Regras de negócio como código testado.** Cada limite e regra de ranking vive em `src/alavancas.py` sob pytest. Quando uma regra muda (e elas mudam), a suíte mostra exatamente o que mais se moveu.
- **Config como markdown legível.** Os limites ficam ao lado da prosa que os justifica, em um arquivo que uma gerente de loja consegue ler e um agente consegue editar com segurança.

## Exemplo de saída

Veja [examples/briefing-example.md](examples/briefing-example.md) com o briefing gerado pelo comando do Começo rápido. O xlsx é gerado localmente e não é versionado.

---

Feito com Claude Code · Parte do [portfólio de Agatha Gioielli](https://portfolio-site.agathagioielli.workers.dev) · English: [README.md](README.md)
