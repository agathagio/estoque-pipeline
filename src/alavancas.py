"""Aplicação dos critérios das três alavancas + alertas."""
import pandas as pd

from categorize import CATEGORIA_VIGENTE, CATEGORIA_PERMANENTE, CATEGORIA_ANTIGA

LIMITES_DEFAULT = {
    "vestuario": 6,
    "calcado": 3,
    "bijuteria_acessorios": 3,
}


def classificar_tipo_para_limite(*, tipo: str, grupo: str) -> str:
    """Mapeia TIPO_PRODUTO + GRUPO_PRODUTO para chave dos LIMITES.

    - Calçado: GRUPO contém "CALCADO" ou "CALÇADO" (case-insensitive)
    - Bijuteria/acessório: TIPO em {BIJUTERIA, ACESSORIOS, ACESSÓRIOS}
    - Default: vestuario
    """
    g = (grupo or "").upper()
    t = (tipo or "").upper()
    if "CALCADO" in g or "CALÇADO" in g:
        return "calcado"
    if t in {"BIJUTERIA", "ACESSORIOS", "ACESSÓRIOS"}:
        return "bijuteria_acessorios"
    return "vestuario"


def candidatos_reposicao(df: pd.DataFrame, *, limites: dict, permanente_mult: int) -> pd.DataFrame:
    """Filtra DF agregado em candidatos a reposição, ordenados.

    Critérios (qualquer um):
    1. ESTOQUE_TOTAL ≤ limite[tipo]
    2. GRADE_FURADA ≥ 2
    3. CATEGORIA == PERMANENTE e ESTOQUE_TOTAL < permanente_mult × limite[tipo]

    Ranking: permanente primeiro, depois DIAS_SEM_VENDA ascendente.
    """
    elegivel = df[df["CATEGORIA"].isin([CATEGORIA_VIGENTE, CATEGORIA_PERMANENTE])].copy()
    if len(elegivel) == 0:
        return elegivel

    elegivel["TIPO_LIMITE"] = elegivel.apply(
        lambda r: classificar_tipo_para_limite(tipo=r["TIPO_PRODUTO"], grupo=r["GRUPO_PRODUTO"]),
        axis=1,
    )
    elegivel["LIMITE"] = elegivel["TIPO_LIMITE"].map(limites)
    elegivel["FLAG_PRIORIDADE"] = elegivel["CATEGORIA"] == CATEGORIA_PERMANENTE

    estoque_baixo = elegivel["ESTOQUE_TOTAL"] <= elegivel["LIMITE"]
    grade_furada = elegivel["GRADE_FURADA"] >= 2
    perm_abaixo = (
        (elegivel["CATEGORIA"] == CATEGORIA_PERMANENTE)
        & (elegivel["ESTOQUE_TOTAL"] < permanente_mult * elegivel["LIMITE"])
    )

    candidatos = elegivel[estoque_baixo | grade_furada | perm_abaixo].copy()

    # Ranking: permanente primeiro, depois DIAS_SEM_VENDA ascendente (None vai pro fim)
    candidatos["_rank_dias"] = candidatos["DIAS_SEM_VENDA"].fillna(10**9)
    candidatos = candidatos.sort_values(
        by=["FLAG_PRIORIDADE", "_rank_dias"],
        ascending=[False, True],
    ).drop(columns=["_rank_dias"])

    return candidatos


REGRA_BINARIA = "binaria"
REGRA_REFORCO = "reforco"


def sugestoes_transferencia(df_skutamanho: pd.DataFrame) -> pd.DataFrame:
    """Aplica regras de transferência ecom → loja física por SKU+tamanho.

    Regras:
    - Binária: LOJA == 0 e ECOM >= 2 → mover 1 (mantém ≥1 no ecom)
    - Reforço: LOJA == 1 e ECOM >= 4 → mover 1 (reforça grade loja física)

    Só vigente + permanente. Antiga é ignorada.
    Output: DF ordenado: binária primeiro, depois agrupada por produto, ECOM desc.
    """
    elegivel = df_skutamanho[
        df_skutamanho["CATEGORIA"].isin([CATEGORIA_VIGENTE, CATEGORIA_PERMANENTE])
    ].copy()
    if len(elegivel) == 0:
        return elegivel.assign(
            LOJA_ATUAL=0, ECOM_ATUAL=0, MOVER=0,
            LOJA_DEPOIS=0, ECOM_DEPOIS=0, REGRA_APLICADA="",
        )

    is_binaria = (elegivel["LOJA"] == 0) & (elegivel["ECOM"] >= 2)
    is_reforco = (elegivel["LOJA"] == 1) & (elegivel["ECOM"] >= 4)

    candidatas = elegivel[is_binaria | is_reforco].copy()
    if len(candidatas) == 0:
        return candidatas.assign(
            LOJA_ATUAL=0, ECOM_ATUAL=0, MOVER=0,
            LOJA_DEPOIS=0, ECOM_DEPOIS=0, REGRA_APLICADA="",
        )

    candidatas["REGRA_APLICADA"] = REGRA_BINARIA
    candidatas.loc[
        (candidatas["LOJA"] == 1) & (candidatas["ECOM"] >= 4),
        "REGRA_APLICADA",
    ] = REGRA_REFORCO
    candidatas["MOVER"] = 1
    candidatas["LOJA_DEPOIS"] = candidatas["LOJA"] + 1
    candidatas["ECOM_DEPOIS"] = candidatas["ECOM"] - 1

    candidatas = candidatas.rename(columns={"LOJA": "LOJA_ATUAL", "ECOM": "ECOM_ATUAL"})

    ordem = {REGRA_BINARIA: 0, REGRA_REFORCO: 1}
    candidatas["_ord_regra"] = candidatas["REGRA_APLICADA"].map(ordem)
    candidatas = candidatas.sort_values(
        by=["_ord_regra", "PRODUTO", "ECOM_ATUAL"],
        ascending=[True, True, False],
    ).drop(columns=["_ord_regra"]).reset_index(drop=True)

    return candidatas


SALDAO_SAUDAVEL = "saudavel"
SALDAO_ATENCAO = "atencao"
SALDAO_DESCONTINUAR = "descontinuar"


def classificar_saldao(df: pd.DataFrame, *, dias_atencao_min: int,
                       dias_descontinuar: int, grade_descontinuar_max: int) -> pd.DataFrame:
    """Classifica antigas em três subgrupos.

    Ordem de avaliação (primeiro match vence):
    1. descontinuar: DIAS_SEM_VENDA > dias_descontinuar OU GRADE_RESTANTE ≤ grade_descontinuar_max
    2. atencao: dias_atencao_min ≤ DIAS_SEM_VENDA (e não cai em descontinuar)
    3. saudavel: caso contrário (DIAS < dias_atencao_min e GRADE > grade_descontinuar_max)

    Ordena por SUBGRUPO (descontinuar > atenção > saudável) e dentro de cada por VALOR_PARADO desc.
    """
    antigas = df[df["CATEGORIA"] == CATEGORIA_ANTIGA].copy()
    if len(antigas) == 0:
        return antigas.assign(SUBGRUPO="")

    dias = antigas["DIAS_SEM_VENDA"].fillna(10**9)
    descontinuar = (dias > dias_descontinuar) | (antigas["GRADE_RESTANTE"] <= grade_descontinuar_max)
    atencao = (dias >= dias_atencao_min) & ~descontinuar

    antigas["SUBGRUPO"] = SALDAO_SAUDAVEL
    antigas.loc[atencao, "SUBGRUPO"] = SALDAO_ATENCAO
    antigas.loc[descontinuar, "SUBGRUPO"] = SALDAO_DESCONTINUAR

    ordem = {SALDAO_DESCONTINUAR: 0, SALDAO_ATENCAO: 1, SALDAO_SAUDAVEL: 2}
    antigas["_ord"] = antigas["SUBGRUPO"].map(ordem)
    antigas = antigas.sort_values(
        by=["_ord", "VALOR_PARADO"],
        ascending=[True, False],
    ).drop(columns=["_ord"]).reset_index(drop=True)

    return antigas


ALERTA_ESTOQUE_NEGATIVO = "estoque_negativo"
ALERTA_SEM_VENDA_ALTA_QTD = "sem_venda_alta_qtd"


def detectar_alertas(df_categorizado: pd.DataFrame, *, sem_venda_qtd_min: int = 5) -> pd.DataFrame:
    """Detecta linhas problemáticas.

    Regras:
    - estoque_negativo: ESTOQUE < 0 (em qualquer filial relevante)
    - sem_venda_alta_qtd: ULTIMA_SAIDA NaT e ESTOQUE > sem_venda_qtd_min

    Considera filiais LOJA, ECOM e MATRIZ. Ignora CONSERTO e MARKETING.
    """
    from categorize import FILIAL_LOJA, FILIAL_ECOM, FILIAL_MATRIZ

    rel = df_categorizado[
        df_categorizado["ESCOPO_FILIAL"].isin([FILIAL_LOJA, FILIAL_ECOM, FILIAL_MATRIZ])
    ].copy()

    rows = []
    for _, r in rel.iterrows():
        if r["ESTOQUE"] < 0:
            rows.append(_alerta_row(r, ALERTA_ESTOQUE_NEGATIVO))
        elif pd.isna(r["ULTIMA_SAIDA"]) and r["ESTOQUE"] > sem_venda_qtd_min:
            rows.append(_alerta_row(r, ALERTA_SEM_VENDA_ALTA_QTD))

    if not rows:
        return pd.DataFrame(columns=["PRODUTO", "DESC_PRODUTO", "COR_PRODUTO",
                                     "DESC_COR_PRODUTO", "FILIAL", "ESTOQUE", "MOTIVO_ALERTA"])
    return pd.DataFrame(rows)


def _alerta_row(r, motivo):
    return {
        "PRODUTO": r["PRODUTO"], "DESC_PRODUTO": r["DESC_PRODUTO"],
        "COR_PRODUTO": r["COR_PRODUTO"], "DESC_COR_PRODUTO": r["DESC_COR_PRODUTO"],
        "FILIAL": r["FILIAL"], "ESTOQUE": r["ESTOQUE"], "MOTIVO_ALERTA": motivo,
    }
