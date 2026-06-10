"""Tests for metrics.py — agregação por SKU e métricas."""
import pytest
import pandas as pd
from datetime import datetime
from loader import load_csv
from categorize import categorize
from metrics import aggregate_produto_cor, aggregate_produto_cor_tamanho


@pytest.fixture
def df(sample_csv_path):
    return categorize(load_csv(sample_csv_path), colecao_vigente="INV26")


def test_aggregate_produto_cor_one_row_per_pair(df):
    """Agregação resulta em uma linha por (PRODUTO, COR_PRODUTO)."""
    result = aggregate_produto_cor(df)
    grouped = result.groupby(["PRODUTO", "COR_PRODUTO"]).size()
    assert (grouped == 1).all()


def test_estoque_loja_ecom_separated(df):
    """Coluna ESTOQUE_LOJA soma só linhas LOJA, ESTOQUE_ECOM só ECOM."""
    result = aggregate_produto_cor(df)
    # Caso 1: 01.01.0001 cor 100 — loja física 0/0/0/0=0, Ecom 1/2/4/3=10
    row = result[(result["PRODUTO"] == "01.01.0001") & (result["COR_PRODUTO"] == "100")]
    assert len(row) == 1
    assert row.iloc[0]["ESTOQUE_LOJA"] == 0
    assert row.iloc[0]["ESTOQUE_ECOM"] == 10


def test_grade_restante_count_sizes_with_qty(df):
    """GRADE_RESTANTE = nº de tamanhos com qty>0 somando loja física+Ecom."""
    result = aggregate_produto_cor(df)
    row = result[(result["PRODUTO"] == "01.01.0001") & (result["COR_PRODUTO"] == "100")]
    # loja física 0/0/0/0 + Ecom 1/2/4/3 = 1/2/4/3 → 4 tamanhos com qty
    assert row.iloc[0]["GRADE_RESTANTE"] == 4


def test_grade_furada_count_zeros(df):
    """GRADE_FURADA = nº de tamanhos da grade com 0 peças (loja física+Ecom)."""
    # Caso 3: 01.01.0003 cor 300 — loja física 1/0/1/0, Ecom 1/0/0/0 → totais 2/0/1/0 → grade furada 2
    result = aggregate_produto_cor(df)
    row = result[(result["PRODUTO"] == "01.01.0003") & (result["COR_PRODUTO"] == "300")]
    if len(row) > 0:
        assert row.iloc[0]["GRADE_FURADA"] == 2


def test_dias_sem_venda(df):
    """DIAS_SEM_VENDA = hoje − max(ULTIMA_SAIDA loja física, Ecom)."""
    hoje = datetime(2026, 4, 27)
    result = aggregate_produto_cor(df, hoje=hoje)
    row = result[(result["PRODUTO"] == "01.01.0001") & (result["COR_PRODUTO"] == "100")]
    # loja física última saída há 3 dias; Ecom há 5; max = 3 dias atrás
    assert row.iloc[0]["DIAS_SEM_VENDA"] == 3


def test_valor_parado(df):
    """VALOR_PARADO = ESTOQUE_TOTAL × CUSTO_REPOSICAO1."""
    result = aggregate_produto_cor(df)
    row = result[(result["PRODUTO"] == "01.01.0001") & (result["COR_PRODUTO"] == "100")]
    # Total loja física+Ecom = 0 + 10 = 10; custo 80 → 800
    assert row.iloc[0]["VALOR_PARADO"] == 800


def test_dias_sem_venda_inf_when_never_sold(df):
    """Se nem loja física nem Ecom têm ULTIMA_SAIDA, DIAS_SEM_VENDA é None."""
    result = aggregate_produto_cor(df)
    row = result[(result["PRODUTO"] == "01.01.0501") & (result["COR_PRODUTO"] == "100")]
    if len(row) > 0:
        assert pd.isna(row.iloc[0]["DIAS_SEM_VENDA"]) or row.iloc[0]["DIAS_SEM_VENDA"] is None


def test_aggregate_skutamanho_returns_per_size(df):
    """Granularidade SKU+tamanho: uma linha por (PRODUTO, COR, TAMANHO)."""
    result = aggregate_produto_cor_tamanho(df)
    rows_001 = result[(result["PRODUTO"] == "01.01.0001") & (result["COR_PRODUTO"] == "100")]
    assert len(rows_001) == 4
    sizes = set(rows_001["TAMANHO"])
    assert sizes == {"PP", "P", "M", "G"}


def test_aggregate_skutamanho_separates_filial(df):
    """Cada linha tem LOJA e ECOM separados por tamanho."""
    result = aggregate_produto_cor_tamanho(df)
    row_m = result[
        (result["PRODUTO"] == "01.01.0001")
        & (result["COR_PRODUTO"] == "100")
        & (result["TAMANHO"] == "M")
    ]
    assert len(row_m) == 1
    assert row_m.iloc[0]["LOJA"] == 0
    assert row_m.iloc[0]["ECOM"] == 4


def test_matriz_excluida_de_aggregations(df):
    """ESCOPO_FILIAL=MATRIZ não entra em ESTOQUE_LOJA nem ESTOQUE_ECOM."""
    # Caso 1 tem matriz 10/10/10/10 (40 peças); não deve aparecer no total
    result = aggregate_produto_cor(df)
    row = result[(result["PRODUTO"] == "01.01.0001") & (result["COR_PRODUTO"] == "100")]
    assert row.iloc[0]["ESTOQUE_LOJA"] + row.iloc[0]["ESTOQUE_ECOM"] == 10
