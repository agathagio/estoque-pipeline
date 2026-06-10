"""Tests for loader.py — CSV → DataFrame com tamanhos expandidos."""
import pytest
import pandas as pd
from loader import load_csv, GRADES


def test_load_csv_returns_dataframe(sample_csv_path):
    df = load_csv(sample_csv_path)
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0


def test_load_csv_has_required_columns(sample_csv_path):
    df = load_csv(sample_csv_path)
    required = {"PRODUTO", "COR_PRODUTO", "FILIAL", "DESC_PRODUTO",
                "COLECAO", "GRADE", "LINHA", "PERIODO_PCP", "TIPO_PRODUTO",
                "GRUPO_PRODUTO", "ESTOQUE", "ULTIMA_SAIDA", "ULTIMA_ENTRADA",
                "CUSTO_REPOSICAO1", "TAMANHOS"}
    assert required.issubset(df.columns)


def test_strings_are_stripped(sample_csv_path):
    df = load_csv(sample_csv_path)
    # CSV do ERP tem strings com padding de espaços; loader deve fazer strip
    for v in df["PRODUTO"]:
        if isinstance(v, str):
            assert v == v.strip()


def test_pmg_grade_expansion(sample_csv_path):
    """Para grade PMG, TAMANHOS deve mapear para PP, P, M, G."""
    df = load_csv(sample_csv_path)
    pmg_rows = df[df["GRADE"] == "PMG"]
    assert len(pmg_rows) > 0
    first = pmg_rows.iloc[0]
    assert set(first["TAMANHOS"].keys()) == {"PP", "P", "M", "G"}


def test_calcado_grade_skips_es1(sample_csv_path):
    """CLD 34 AO 39 começa em ES2 (ES1 reservado para 33)."""
    df = load_csv(sample_csv_path)
    cld_rows = df[df["GRADE"] == "CLD 34 AO 39"]
    if len(cld_rows) == 0:
        pytest.skip("Fixture não tem calçado")
    first = cld_rows.iloc[0]
    assert set(first["TAMANHOS"].keys()) == {"34", "35", "36", "37", "38", "39"}


def test_unico_grade(sample_csv_path):
    df = load_csv(sample_csv_path)
    unico = df[df["GRADE"] == "UNICO"]
    if len(unico) > 0:
        first = unico.iloc[0]
        assert set(first["TAMANHOS"].keys()) == {"UN"}


def test_dates_parsed(sample_csv_path):
    """ULTIMA_SAIDA e ULTIMA_ENTRADA viram pd.Timestamp ou NaT."""
    df = load_csv(sample_csv_path)
    nonempty = df[df["ULTIMA_SAIDA"].notna()]
    if len(nonempty) > 0:
        assert pd.api.types.is_datetime64_any_dtype(nonempty["ULTIMA_SAIDA"])


def test_estoque_is_numeric(sample_csv_path):
    df = load_csv(sample_csv_path)
    assert pd.api.types.is_numeric_dtype(df["ESTOQUE"])


def test_grades_dict_present():
    """O dict GRADES é exportado e tem as 4 grades documentadas."""
    assert "UNICO" in GRADES
    assert "PMG" in GRADES
    assert "36 A 44" in GRADES
    assert "CLD 34 AO 39" in GRADES


def test_pmg_estoque_correct_for_caso1(sample_csv_path):
    """Caso 1 fixture: 01.01.0001 cor 100 ECOM, ES1=1 ES2=2 ES3=4 ES4=3 → tamanhos PP=1, P=2, M=4, G=3."""
    df = load_csv(sample_csv_path)
    row = df[
        (df["PRODUTO"] == "01.01.0001")
        & (df["COR_PRODUTO"] == "100")
        & (df["FILIAL"] == "AURORA E-COMMERCE")
    ]
    assert len(row) == 1
    tam = row.iloc[0]["TAMANHOS"]
    assert tam == {"PP": 1, "P": 2, "M": 4, "G": 3}
