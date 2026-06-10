"""Categorização de cada linha do estoque por situação de coleção e filial."""
import pandas as pd

CATEGORIA_VIGENTE = "VIGENTE"
CATEGORIA_PERMANENTE = "PERMANENTE"
CATEGORIA_ANTIGA = "ANTIGA"

FILIAL_LOJA = "LOJA"
FILIAL_ECOM = "ECOM"
FILIAL_MATRIZ = "MATRIZ"
FILIAL_IGNORADO = "IGNORADO"

_FILIAL_MAP = {
    "AURORA SHOPPING": FILIAL_LOJA,
    "AURORA E-COMMERCE": FILIAL_ECOM,
    "AURORA MATRIZ": FILIAL_MATRIZ,
    "AURORA CONSERTO": FILIAL_IGNORADO,
    "AURORA MARKETING": FILIAL_IGNORADO,
}


def categorize(df: pd.DataFrame, *, colecao_vigente: str) -> pd.DataFrame:
    """Adiciona colunas CATEGORIA e ESCOPO_FILIAL ao DataFrame.

    Regras:
    - PERMANENTE se PERIODO_PCP contém "PERMANENTE" (case-insensitive). Tem
      prioridade sobre coleção — peça permanente nunca é antiga.
    - VIGENTE se COLECAO == colecao_vigente e não é permanente.
    - ANTIGA caso contrário.

    - ESCOPO_FILIAL mapeado por nome literal da filial (ver _FILIAL_MAP).
      Filial não conhecida → IGNORADO.
    """
    out = df.copy()

    is_permanente = out["PERIODO_PCP"].str.contains("PERMANENTE", case=False, na=False)
    is_vigente = (out["COLECAO"] == colecao_vigente) & ~is_permanente

    out["CATEGORIA"] = CATEGORIA_ANTIGA
    out.loc[is_vigente, "CATEGORIA"] = CATEGORIA_VIGENTE
    out.loc[is_permanente, "CATEGORIA"] = CATEGORIA_PERMANENTE

    out["ESCOPO_FILIAL"] = out["FILIAL"].map(_FILIAL_MAP).fillna(FILIAL_IGNORADO)
    return out
