"""Agregação por SKU e cálculo de métricas para alavancas."""
from datetime import datetime
import pandas as pd

from categorize import FILIAL_LOJA, FILIAL_ECOM
from loader import GRADES


def aggregate_produto_cor(df: pd.DataFrame, *, hoje: datetime | None = None) -> pd.DataFrame:
    """Devolve DF com uma linha por (PRODUTO, COR_PRODUTO).

    Considera apenas linhas com ESCOPO_FILIAL ∈ {LOJA, ECOM} para somas;
    MATRIZ e IGNORADO ficam de fora.

    Colunas devolvidas:
    - PRODUTO, COR_PRODUTO, DESC_PRODUTO, DESC_COR_PRODUTO
    - TIPO_PRODUTO, GRUPO_PRODUTO, COLECAO, GRADE, LINHA, PERIODO_PCP, CATEGORIA
    - ESTOQUE_LOJA, ESTOQUE_ECOM, ESTOQUE_TOTAL
    - TAM_LOJA, TAM_ECOM, TAM_TOTAL (dicts)
    - GRADE_RESTANTE, GRADE_FURADA
    - DIAS_SEM_VENDA (None se nunca vendeu)
    - ULTIMA_SAIDA, ULTIMA_ENTRADA
    - CUSTO_REPOSICAO1, VALOR_PARADO
    """
    hoje = hoje or datetime.now()
    rel = df[df["ESCOPO_FILIAL"].isin([FILIAL_LOJA, FILIAL_ECOM])].copy()

    grupos = rel.groupby(["PRODUTO", "COR_PRODUTO"], as_index=False, sort=False)

    rows = []
    for (produto, cor), g in grupos:
        loja = g[g["ESCOPO_FILIAL"] == FILIAL_LOJA]
        ecom = g[g["ESCOPO_FILIAL"] == FILIAL_ECOM]

        first = g.iloc[0]
        grade = first["GRADE"]
        slots = GRADES.get(grade, {})
        tamanhos_validos = list(slots.values())

        tam_loja = {t: 0 for t in tamanhos_validos}
        tam_ecom = {t: 0 for t in tamanhos_validos}
        for _, r in loja.iterrows():
            for t in tamanhos_validos:
                tam_loja[t] += r["TAMANHOS"].get(t, 0)
        for _, r in ecom.iterrows():
            for t in tamanhos_validos:
                tam_ecom[t] += r["TAMANHOS"].get(t, 0)

        tam_total = {t: tam_loja[t] + tam_ecom[t] for t in tamanhos_validos}

        estoque_loja = sum(tam_loja.values())
        estoque_ecom = sum(tam_ecom.values())
        estoque_total = estoque_loja + estoque_ecom

        grade_restante = sum(1 for v in tam_total.values() if v > 0)
        grade_furada = sum(1 for v in tam_total.values() if v == 0)

        ultima_saida_loja = loja["ULTIMA_SAIDA"].max() if len(loja) else pd.NaT
        ultima_saida_ecom = ecom["ULTIMA_SAIDA"].max() if len(ecom) else pd.NaT
        candidatos = [d for d in [ultima_saida_loja, ultima_saida_ecom] if pd.notna(d)]
        ultima_saida = max(candidatos) if candidatos else pd.NaT
        dias_sem_venda = (hoje - ultima_saida).days if pd.notna(ultima_saida) else None

        ultima_entrada = g["ULTIMA_ENTRADA"].max()

        custo = float(first["CUSTO_REPOSICAO1"] or 0)
        valor_parado = estoque_total * custo

        rows.append({
            "PRODUTO": produto, "COR_PRODUTO": cor,
            "DESC_PRODUTO": first["DESC_PRODUTO"], "DESC_COR_PRODUTO": first["DESC_COR_PRODUTO"],
            "TIPO_PRODUTO": first["TIPO_PRODUTO"], "GRUPO_PRODUTO": first["GRUPO_PRODUTO"],
            "COLECAO": first["COLECAO"], "GRADE": grade, "LINHA": first["LINHA"],
            "PERIODO_PCP": first["PERIODO_PCP"], "CATEGORIA": first["CATEGORIA"],
            "ESTOQUE_LOJA": estoque_loja, "ESTOQUE_ECOM": estoque_ecom, "ESTOQUE_TOTAL": estoque_total,
            "TAM_LOJA": tam_loja, "TAM_ECOM": tam_ecom, "TAM_TOTAL": tam_total,
            "GRADE_RESTANTE": grade_restante, "GRADE_FURADA": grade_furada,
            "ULTIMA_SAIDA": ultima_saida, "ULTIMA_ENTRADA": ultima_entrada,
            "DIAS_SEM_VENDA": dias_sem_venda,
            "CUSTO_REPOSICAO1": custo, "VALOR_PARADO": valor_parado,
        })

    return pd.DataFrame(rows)


def aggregate_produto_cor_tamanho(df: pd.DataFrame) -> pd.DataFrame:
    """Devolve DF com uma linha por (PRODUTO, COR, TAMANHO) com qty loja física/Ecom.

    Útil pra alavanca de transferência (que decide por SKU+tamanho).
    """
    rel = df[df["ESCOPO_FILIAL"].isin([FILIAL_LOJA, FILIAL_ECOM])].copy()
    rows = []
    grupos = rel.groupby(["PRODUTO", "COR_PRODUTO"], as_index=False, sort=False)

    for (produto, cor), g in grupos:
        first = g.iloc[0]
        grade = first["GRADE"]
        slots = GRADES.get(grade, {})
        tamanhos_validos = list(slots.values())

        for tam in tamanhos_validos:
            loja_qty = sum(
                int(r["TAMANHOS"].get(tam, 0))
                for _, r in g[g["ESCOPO_FILIAL"] == FILIAL_LOJA].iterrows()
            )
            ecom_qty = sum(
                int(r["TAMANHOS"].get(tam, 0))
                for _, r in g[g["ESCOPO_FILIAL"] == FILIAL_ECOM].iterrows()
            )
            rows.append({
                "PRODUTO": produto, "COR_PRODUTO": cor, "TAMANHO": tam,
                "DESC_PRODUTO": first["DESC_PRODUTO"], "DESC_COR_PRODUTO": first["DESC_COR_PRODUTO"],
                "CATEGORIA": first["CATEGORIA"], "COLECAO": first["COLECAO"],
                "GRUPO_PRODUTO": first["GRUPO_PRODUTO"],
                "LOJA": loja_qty, "ECOM": ecom_qty,
            })

    return pd.DataFrame(rows)
