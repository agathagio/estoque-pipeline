"""Gera sample_estoque_total.csv com casos de teste para a rotina-estoque.

Cobre 12 casos que exercitam toda a lógica do pipeline:
1. Vigente PMG normal — transferência binária (loja física zerou de M)
2. Vigente PMG — regra reforço (loja física=1, Ecom=5)
3. Vigente PMG — estoque baixo total (reposição)
4. Permanente — sempre prioridade
5. Antiga saldão saudável
6. Antiga saldão atenção pura
7. Antiga descontinuar por dias
8. Antiga descontinuar por grade
9. Calçado vigente reposição (grade CLD 34 AO 39, ES2-ES7)
10. Bijuteria vigente reposição (grade UNICO, ES1)
11. Estoque negativo (alerta)
12. Sem venda + alta qtd (alerta)
"""
import csv
from datetime import datetime, timedelta
from pathlib import Path

HOJE = datetime(2026, 4, 27)

HEADER = [
    "TIPO_FILIAL", "PRODUTO", "COR_PRODUTO", "FILIAL",
    "DATA_CUSTO_MEDIO", "DATA_ULT_CUSTO",
    "ULTIMA_SAIDA", "ULTIMA_ENTRADA",
    "DISPONIVEL", "ESTOQUE", "EMBALADO", "TRANSITO", "FAT_DEV",
] + [f"ES{i}" for i in range(1, 49)] + [
    "TABELA_OPERACOES", "TABELA_MEDIDAS",
    "TIPO_PRODUTO", "DESC_PRODUTO", "GRUPO_PRODUTO", "SUBGRUPO_PRODUTO",
    "COLECAO", "GRADE", "LINHA", "GRIFFE", "CARTELA", "UNIDADE", "PESO",
    "REVENDA", "MODELAGEM", "FABRICANTE", "REFER_FABRICANTE",
    "VARIA_PRECO_COR", "VARIA_PRECO_TAM", "PONTEIRO_PRECO_TAM",
    "ESTILISTA", "MODELISTA", "PERIODO_PCP", "GIRO_ENTREGA",
    "DESC_COR_PRODUTO", "TINTURARIA_LAVAGEM", "TIPO_LAVAGEM_TINTURARIA",
    "MATERIAL", "COR_MATERIAL", "ETIQUETA",
    "CUSTO_MEDIO1", "CUSTO_MEDIO2", "CUSTO_MEDIO3", "CUSTO_MEDIO4",
    "ULTIMO_CUSTO1", "ULTIMO_CUSTO4", "ULTIMO_CUSTO3", "ULTIMO_CUSTO2",
    "CUSTO4_A_VALORIZAR", "CUSTO3_A_VALORIZAR", "CUSTO2_A_VALORIZAR", "CUSTO1_A_VALORIZAR",
    "VALOR_ESTOQUE", "VALOR_DISPONIVEL", "VALOR_EMBALADO", "VALOR_TRANSITO",
] + [f"EMB{i}" for i in range(1, 49)] + [
    "CUSTO_REPOSICAO1", "CUSTO_REPOSICAO2", "CUSTO_REPOSICAO3", "CUSTO_REPOSICAO4",
    "VARIA_CUSTO_COR", "VARIA_CUSTO_TAM",
    "EMPRESA", "MATRIZ_FISCAL", "MAT_CONTABIL", "INATIVO",
    "CATEGORIA_PRODUTO", "SUBCATEGORIA_PRODUTO",
    "CUSTO_REP_UNITARIO", "CUSTO_REP_TOTAL",
] + [f"EN{i}" for i in range(1, 49)]


def row(produto, cor, filial, *, tipo, desc_produto, grupo, colecao, grade,
        linha, periodo, desc_cor, custo_rep, ultima_saida_dias_atras=10,
        ultima_entrada_dias_atras=30, **es_kwargs):
    """Constrói uma linha completa do CSV.

    es_kwargs aceita ES1=1, ES2=2, ... etc.
    Slots não passados ficam zerados.
    Para ULTIMA_SAIDA vazia (peça nunca vendeu), passe ultima_saida_dias_atras=None.
    """
    es = [es_kwargs.get(f"ES{i}", 0) for i in range(1, 49)]
    estoque = sum(e for e in es if e is not None)
    if ultima_saida_dias_atras is None:
        ultima_saida = ""
    else:
        ultima_saida = (HOJE - timedelta(days=ultima_saida_dias_atras)).strftime("%d/%m/%y")
    ultima_entrada = (HOJE - timedelta(days=ultima_entrada_dias_atras)).strftime("%d/%m/%y")

    record = {h: "" for h in HEADER}
    record.update({
        "TIPO_FILIAL": "MATRIZ",
        "PRODUTO": produto,
        "COR_PRODUTO": cor,
        "FILIAL": filial,
        "ULTIMA_SAIDA": ultima_saida,
        "ULTIMA_ENTRADA": ultima_entrada,
        "ESTOQUE": estoque,
        "DISPONIVEL": 0,
        "EMBALADO": 0,
        "TRANSITO": 0,
        "FAT_DEV": 0,
        "TIPO_PRODUTO": tipo,
        "DESC_PRODUTO": desc_produto,
        "GRUPO_PRODUTO": grupo,
        "COLECAO": colecao,
        "GRADE": grade,
        "LINHA": linha,
        "PERIODO_PCP": periodo,
        "DESC_COR_PRODUTO": desc_cor,
        "CUSTO_REPOSICAO1": custo_rep,
    })
    for i, val in enumerate(es, start=1):
        record[f"ES{i}"] = val
    return [record[h] for h in HEADER]


def _format_field(v):
    """Strings entre aspas duplas; numéricos sem aspas; vazio sem aspas."""
    if v == "" or v is None:
        return ""
    if isinstance(v, (int, float)):
        return str(v)
    return f'"{v}"'


def main():
    rows = []

    # ---- CASO 1: Vigente PMG normal — transferência binária ----
    # Produto 01.01.0001/100 BLUSA INV26 PMG
    # LOJA 0/0/0/0; ECOM 1/2/4/3; MATRIZ 10/10/10/10 (ignorada); CONSERTO 2/0/0/0 (ignorada)
    common1 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 1", grupo="BLUSA",
        colecao="INV26", grade="PMG", linha="PROPRIA",
        periodo="INV26", desc_cor="PRETO", custo_rep=80,
    )
    rows.append(row("01.01.0001", "100", "AURORA SHOPPING", **common1,
                    ultima_saida_dias_atras=3,
                    ES1=0, ES2=0, ES3=0, ES4=0))
    rows.append(row("01.01.0001", "100", "AURORA E-COMMERCE", **common1,
                    ultima_saida_dias_atras=5,
                    ES1=1, ES2=2, ES3=4, ES4=3))
    rows.append(row("01.01.0001", "100", "AURORA MATRIZ", **common1,
                    ES1=10, ES2=10, ES3=10, ES4=10))
    rows.append(row("01.01.0001", "100", "AURORA CONSERTO", **common1,
                    ES1=2, ES2=0, ES3=0, ES4=0))

    # ---- CASO 2: Vigente PMG — regra reforço (loja física=1, Ecom=5) ----
    common2 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 2", grupo="BLUSA",
        colecao="INV26", grade="PMG", linha="PROPRIA",
        periodo="INV26", desc_cor="BRANCO", custo_rep=80,
    )
    rows.append(row("01.01.0002", "200", "AURORA SHOPPING", **common2,
                    ES1=0, ES2=1, ES3=0, ES4=0))
    rows.append(row("01.01.0002", "200", "AURORA E-COMMERCE", **common2,
                    ES1=1, ES2=2, ES3=5, ES4=2))
    rows.append(row("01.01.0002", "200", "AURORA MARKETING", **common2,
                    ES1=1, ES2=0, ES3=0, ES4=0))

    # ---- CASO 3: Vigente PMG — estoque baixo total (reposição) ----
    # LOJA 1/0/1/0; ECOM 1/0/0/0 → total 3 ≤6, grade restante 2 (PP, M), grade furada 2 (P, G)
    common3 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 3", grupo="BLUSA",
        colecao="INV26", grade="PMG", linha="PROPRIA",
        periodo="INV26", desc_cor="VERDE", custo_rep=80,
    )
    rows.append(row("01.01.0003", "300", "AURORA SHOPPING", **common3,
                    ES1=1, ES2=0, ES3=1, ES4=0))
    rows.append(row("01.01.0003", "300", "AURORA E-COMMERCE", **common3,
                    ES1=1, ES2=0, ES3=0, ES4=0))

    # ---- CASO 4: Permanente — sempre prioridade ----
    # CALÇA PERMANENTE PMG; LOJA 2/2/2/2; ECOM 0/1/1/1 → total 11 < 2*6=12
    common4 = dict(
        tipo="VESTUARIO", desc_produto="CALCA PERMANENTE TESTE 4", grupo="CALCA",
        colecao="PERM", grade="PMG", linha="PROPRIA",
        periodo="CORE PERMANENTE", desc_cor="PRETO", custo_rep=80,
    )
    rows.append(row("09.01.0099", "100", "AURORA SHOPPING", **common4,
                    ES1=2, ES2=2, ES3=2, ES4=2))
    rows.append(row("09.01.0099", "100", "AURORA E-COMMERCE", **common4,
                    ES1=0, ES2=1, ES3=1, ES4=1))

    # ---- CASO 5: Antiga saldão saudável ----
    # BLUSA VER25 PMG; LOJA 1/2/2/1; ECOM 1/1/1/1; última saída 5 dias atrás; grade 4
    common5 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 5", grupo="BLUSA",
        colecao="VER25", grade="PMG", linha="PROPRIA",
        periodo="VER25", desc_cor="AZUL", custo_rep=80,
    )
    rows.append(row("01.01.0100", "100", "AURORA SHOPPING", **common5,
                    ultima_saida_dias_atras=5,
                    ES1=1, ES2=2, ES3=2, ES4=1))
    rows.append(row("01.01.0100", "100", "AURORA E-COMMERCE", **common5,
                    ultima_saida_dias_atras=5,
                    ES1=1, ES2=1, ES3=1, ES4=1))

    # ---- CASO 6: Antiga saldão atenção pura ----
    # última saída 30 dias atrás, grade 4 → atencao
    common6 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 6", grupo="BLUSA",
        colecao="VER25", grade="PMG", linha="PROPRIA",
        periodo="VER25", desc_cor="AMARELO", custo_rep=80,
    )
    rows.append(row("01.01.0104", "100", "AURORA SHOPPING", **common6,
                    ultima_saida_dias_atras=30,
                    ES1=1, ES2=1, ES3=1, ES4=1))
    rows.append(row("01.01.0104", "100", "AURORA E-COMMERCE", **common6,
                    ultima_saida_dias_atras=30,
                    ES1=1, ES2=1, ES3=1, ES4=1))

    # ---- CASO 7: Antiga descontinuar por dias ----
    # LOJA 1/1/0/0; ECOM 0/1/1/1; última saída 70 dias; grade 3 (PP, P/M, G→presente)
    common7 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 7", grupo="BLUSA",
        colecao="VER25", grade="PMG", linha="PROPRIA",
        periodo="VER25", desc_cor="ROSA", custo_rep=80,
    )
    rows.append(row("01.01.0102", "100", "AURORA SHOPPING", **common7,
                    ultima_saida_dias_atras=70,
                    ES1=1, ES2=1, ES3=0, ES4=0))
    rows.append(row("01.01.0102", "100", "AURORA E-COMMERCE", **common7,
                    ultima_saida_dias_atras=70,
                    ES1=0, ES2=1, ES3=1, ES4=1))

    # ---- CASO 8: Antiga descontinuar por grade ----
    # LOJA 0/1/0/0; ECOM 0/0/0/0; última saída 20 dias; grade 1 → descontinuar
    common8 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 8", grupo="BLUSA",
        colecao="VER25", grade="PMG", linha="PROPRIA",
        periodo="VER25", desc_cor="LARANJA", custo_rep=80,
    )
    rows.append(row("01.01.0103", "100", "AURORA SHOPPING", **common8,
                    ultima_saida_dias_atras=20,
                    ES1=0, ES2=1, ES3=0, ES4=0))
    rows.append(row("01.01.0103", "100", "AURORA E-COMMERCE", **common8,
                    ultima_saida_dias_atras=20,
                    ES1=0, ES2=0, ES3=0, ES4=0))

    # ---- CASO 9: Calçado vigente reposição (grade CLD 34 AO 39, ES2-ES7) ----
    # LOJA 0/1/1/0/0/0; ECOM 0/0/1/0/0/0 (slots ES2-ES7); total=3 ≤3 → reposição
    common9 = dict(
        tipo="CALCADO", desc_produto="CALCADO TESTE 9", grupo="CALCADO",
        colecao="INV26", grade="CLD 34 AO 39", linha="PROPRIA",
        periodo="INV26", desc_cor="MARROM", custo_rep=80,
    )
    rows.append(row("26.03.0001", "100", "AURORA SHOPPING", **common9,
                    ES2=0, ES3=1, ES4=1, ES5=0, ES6=0, ES7=0))
    rows.append(row("26.03.0001", "100", "AURORA E-COMMERCE", **common9,
                    ES2=0, ES3=0, ES4=1, ES5=0, ES6=0, ES7=0))

    # ---- CASO 10: Bijuteria vigente reposição (grade UNICO, ES1) ----
    common10 = dict(
        tipo="BIJUTERIA", desc_produto="BIJUTERIA TESTE 10", grupo="BIJUTERIA",
        colecao="INV26", grade="UNICO", linha="PROPRIA",
        periodo="INV26", desc_cor="DOURADO", custo_rep=80,
    )
    rows.append(row("15.05.0001", "100", "AURORA SHOPPING", **common10, ES1=1))
    rows.append(row("15.05.0001", "100", "AURORA E-COMMERCE", **common10, ES1=1))

    # ---- CASO 11: Estoque negativo (alerta) ----
    common11 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 11", grupo="BLUSA",
        colecao="INV26", grade="PMG", linha="PROPRIA",
        periodo="INV26", desc_cor="VINHO", custo_rep=80,
    )
    rows.append(row("01.01.0500", "100", "AURORA E-COMMERCE", **common11, ES1=-1))

    # ---- CASO 12: Sem venda + alta qtd (alerta) ----
    # ULTIMA_SAIDA vazio; total=20
    common12 = dict(
        tipo="VESTUARIO", desc_produto="BLUSA TESTE 12", grupo="BLUSA",
        colecao="INV26", grade="PMG", linha="PROPRIA",
        periodo="INV26", desc_cor="BEGE", custo_rep=80,
    )
    rows.append(row("01.01.0501", "100", "AURORA SHOPPING", **common12,
                    ultima_saida_dias_atras=None,
                    ES1=3, ES2=3, ES3=3, ES4=3))
    rows.append(row("01.01.0501", "100", "AURORA E-COMMERCE", **common12,
                    ultima_saida_dias_atras=None,
                    ES1=2, ES2=2, ES3=2, ES4=2))

    # ---- Escrita do CSV ----
    out_path = Path(__file__).parent / "sample_estoque_total.csv"
    with open(out_path, "w", newline="", encoding="latin-1") as f:
        # Header sem aspas
        f.write(";".join(HEADER) + "\n")
        for r in rows:
            f.write(";".join(_format_field(v) for v in r) + "\n")

    print(f"Gerado: {out_path}")
    print(f"Linhas de dados: {len(rows)}")
    print(f"Header: {len(HEADER)} colunas")


if __name__ == "__main__":
    main()
