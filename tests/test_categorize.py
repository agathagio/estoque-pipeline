"""Tests for categorize.py — atribuição de CATEGORIA e ESCOPO_FILIAL."""
import pytest
import pandas as pd
from loader import load_csv
from categorize import (
    categorize,
    CATEGORIA_VIGENTE, CATEGORIA_PERMANENTE, CATEGORIA_ANTIGA,
    FILIAL_LOJA, FILIAL_ECOM, FILIAL_MATRIZ, FILIAL_IGNORADO,
)


@pytest.fixture
def df(sample_csv_path):
    return categorize(load_csv(sample_csv_path), colecao_vigente="INV26")


def test_inv26_is_vigente(df):
    inv = df[df["COLECAO"] == "INV26"]
    inv_nao_perm = inv[~inv["PERIODO_PCP"].str.contains("PERMANENTE", na=False)]
    assert (inv_nao_perm["CATEGORIA"] == CATEGORIA_VIGENTE).all()


def test_permanente_overrides_colecao(df):
    perm = df[df["PERIODO_PCP"].str.contains("PERMANENTE", na=False)]
    assert len(perm) > 0
    assert (perm["CATEGORIA"] == CATEGORIA_PERMANENTE).all()


def test_outras_colecoes_sao_antiga(df):
    antiga = df[
        (df["COLECAO"] != "INV26")
        & ~df["PERIODO_PCP"].str.contains("PERMANENTE", na=False)
    ]
    if len(antiga) > 0:
        assert (antiga["CATEGORIA"] == CATEGORIA_ANTIGA).all()


def test_filial_loja(df):
    rows = df[df["FILIAL"] == "AURORA SHOPPING"]
    assert len(rows) > 0
    assert (rows["ESCOPO_FILIAL"] == FILIAL_LOJA).all()


def test_filial_ecom(df):
    rows = df[df["FILIAL"] == "AURORA E-COMMERCE"]
    assert len(rows) > 0
    assert (rows["ESCOPO_FILIAL"] == FILIAL_ECOM).all()


def test_filial_matriz(df):
    rows = df[df["FILIAL"] == "AURORA MATRIZ"]
    assert len(rows) > 0
    assert (rows["ESCOPO_FILIAL"] == FILIAL_MATRIZ).all()


def test_filial_conserto_ignorado(df):
    conserto = df[df["FILIAL"] == "AURORA CONSERTO"]
    if len(conserto) > 0:
        assert (conserto["ESCOPO_FILIAL"] == FILIAL_IGNORADO).all()


def test_filial_marketing_ignorado(df):
    mkt = df[df["FILIAL"] == "AURORA MARKETING"]
    if len(mkt) > 0:
        assert (mkt["ESCOPO_FILIAL"] == FILIAL_IGNORADO).all()
