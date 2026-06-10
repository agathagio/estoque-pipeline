"""Carrega CSV ESTOQUE TOTAL do ERP em DataFrame com tamanhos expandidos."""
from pathlib import Path
import pandas as pd

# Mapeamento slot ES{n} → nome do tamanho, por grade
# Ver view V_ESTOQUE_PRODUTOS do ERP
GRADES = {
    "UNICO":        {1: "UN"},
    "PMG":          {1: "PP", 2: "P", 3: "M", 4: "G"},
    "36 A 44":      {1: "36", 2: "38", 3: "40", 4: "42", 5: "44"},
    "CLD 34 AO 39": {2: "34", 3: "35", 4: "36", 5: "37", 6: "38", 7: "39"},
}

REQUIRED_COLUMNS = [
    "TIPO_FILIAL", "PRODUTO", "COR_PRODUTO", "FILIAL",
    "ULTIMA_SAIDA", "ULTIMA_ENTRADA", "ESTOQUE",
    "TIPO_PRODUTO", "DESC_PRODUTO", "GRUPO_PRODUTO",
    "COLECAO", "GRADE", "LINHA", "PERIODO_PCP",
    "DESC_COR_PRODUTO", "CUSTO_REPOSICAO1",
] + [f"ES{i}" for i in range(1, 49)]


def load_csv(path: Path) -> pd.DataFrame:
    """Carrega CSV ESTOQUE TOTAL e devolve DataFrame com TAMANHOS expandidos.

    - Encoding: latin-1
    - Separador: ;
    - Strip strings (ERP tem padding de espaços)
    - Datas em formato dd/mm/yy → pd.Timestamp
    - Coluna TAMANHOS: dict {tamanho_label: qty} por linha, conforme GRADES
    - Linhas com grade desconhecida ganham TAMANHOS={}
    """
    path = Path(path)
    df = pd.read_csv(
        path,
        sep=";",
        encoding="latin-1",
        dtype=str,
        keep_default_na=False,
    )

    _validate_columns(df)
    _strip_strings(df)
    _convert_numerics(df)
    _convert_dates(df)
    df["TAMANHOS"] = df.apply(_extract_tamanhos, axis=1)
    return df


def _validate_columns(df: pd.DataFrame) -> None:
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(
            f"CSV não contém colunas obrigatórias: {sorted(missing)}. "
            "Verifique se o export é da view V_ESTOQUE_PRODUTOS completa."
        )


def _strip_strings(df: pd.DataFrame) -> None:
    str_cols = ["TIPO_FILIAL", "PRODUTO", "COR_PRODUTO", "FILIAL",
                "TIPO_PRODUTO", "DESC_PRODUTO", "GRUPO_PRODUTO",
                "COLECAO", "GRADE", "LINHA", "PERIODO_PCP",
                "DESC_COR_PRODUTO"]
    for c in str_cols:
        df[c] = df[c].astype(str).str.strip()


def _convert_numerics(df: pd.DataFrame) -> None:
    df["ESTOQUE"] = pd.to_numeric(df["ESTOQUE"], errors="coerce").fillna(0).astype(int)
    df["CUSTO_REPOSICAO1"] = pd.to_numeric(df["CUSTO_REPOSICAO1"], errors="coerce").fillna(0).astype(float)
    for i in range(1, 49):
        col = f"ES{i}"
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)


def _convert_dates(df: pd.DataFrame) -> None:
    for col in ["ULTIMA_SAIDA", "ULTIMA_ENTRADA"]:
        df[col] = pd.to_datetime(df[col], format="%d/%m/%y", errors="coerce")


def _extract_tamanhos(row: pd.Series) -> dict:
    """Extrai dict {tamanho: qty} a partir de ES1..ES48 conforme GRADES."""
    grade = row["GRADE"]
    mapping = GRADES.get(grade)
    if mapping is None:
        return {}
    return {label: int(row[f"ES{slot}"]) for slot, label in mapping.items()}
