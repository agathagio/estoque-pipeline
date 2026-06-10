# Rotina de estoque — 2026-06-10

## Visão geral

- **Loja física:** 39 peças (46% vigente · 21% permanente · 33% antiga)
- **Ecom:** 44 peças (68% vigente · 7% permanente · 25% antiga)
- **Valor parado em antiga:** BRL 1.920,00
- **Aguardando alocação na matriz:** 40 peças

## 🔄 Reposição — top 5

| Produto | Nome | Cor | Tipo | Estoque | Grade | Dias s/ venda | Motivo |
|---|---|---|---|---|---|---|---|
| 09.01.0099 | CALCA PERMANENTE TESTE 4 | PRETO | VESTUARIO | 11 (8L+3E) | 4/4 | 54 | PERMANENTE |
| 01.01.0003 | BLUSA TESTE 3 | VERDE | VESTUARIO | 3 (2L+1E) | 2/4 | 54 | GRADE FURADA |
| 26.03.0001 | CALCADO TESTE 9 | MARROM | CALCADO | 3 (2L+1E) | 2/6 | 54 | GRADE FURADA |
| 15.05.0001 | BIJUTERIA TESTE 10 | DOURADO | BIJUTERIA | 2 (1L+1E) | 1/1 | 54 | ESTOQUE BAIXO |
| 01.01.0500 | BLUSA TESTE 11 | VINHO | VESTUARIO | -1 (0L+-1E) | 0/3 | 54 | GRADE FURADA |

**Ação:** encaminhar pra estilo/produção avaliar

## 📦 Transferência ecom → loja física — 5 SKUs, 5 peças

| Produto | Nome | Cor | Tamanho | Loja | Ecom | Mover | Regra |
|---|---|---|---|---|---|---|---|
| 01.01.0001 | BLUSA TESTE 1 | PRETO | M | 0 | 4 | 1 | binaria |
| 01.01.0001 | BLUSA TESTE 1 | PRETO | G | 0 | 3 | 1 | binaria |
| 01.01.0001 | BLUSA TESTE 1 | PRETO | P | 0 | 2 | 1 | binaria |
| 01.01.0002 | BLUSA TESTE 2 | BRANCO | M | 0 | 5 | 1 | binaria |
| 01.01.0002 | BLUSA TESTE 2 | BRANCO | G | 0 | 2 | 1 | binaria |

**Ação:** combinar movimentação com expedição

## 💸 Saldão

- **Saudável:** 0 SKUs · BRL 0,00
- **Atenção:** 1 SKUs · BRL 800,00
- **Descontinuar:** 3 SKUs · BRL 1.120,00

### Top 1 em atenção

| Produto | Nome | Cor | Coleção | Estoque | Grade | Dias | Valor parado |
|---|---|---|---|---|---|---|---|
| 01.01.0100 | BLUSA TESTE 5 | AZUL | VER25 | 10 | 4 | 49 | BRL 800,00 |

### Top 3 candidatos a descontinuar

| Produto | Nome | Cor | Coleção | Estoque | Grade | Dias | Valor parado |
|---|---|---|---|---|---|---|---|
| 01.01.0104 | BLUSA TESTE 6 | AMARELO | VER25 | 8 | 4 | 74 | BRL 640,00 |
| 01.01.0102 | BLUSA TESTE 7 | ROSA | VER25 | 5 | 4 | 114 | BRL 400,00 |
| 01.01.0103 | BLUSA TESTE 8 | LARANJA | VER25 | 1 | 1 | 64 | BRL 80,00 |

**Ação:** revisar candidatos a descontinuar; decidir destino

## ⚠️ Alertas

- **sem_venda_alta_qtd:** 2 linha(s)
- **estoque_negativo:** 1 linha(s)

| Produto | Nome | Cor | Filial | Estoque | Motivo |
|---|---|---|---|---|---|
| 01.01.0500 | BLUSA TESTE 11 | VINHO | AURORA E-COMMERCE | -1 | estoque_negativo |
| 01.01.0501 | BLUSA TESTE 12 | BEGE | AURORA SHOPPING | 12 | sem_venda_alta_qtd |
| 01.01.0501 | BLUSA TESTE 12 | BEGE | AURORA E-COMMERCE | 8 | sem_venda_alta_qtd |
