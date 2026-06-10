"""Tests for outputs.py — planilha xlsx."""
import pytest
from pathlib import Path
from datetime import datetime
import openpyxl

from loader import load_csv
from categorize import categorize
from metrics import aggregate_produto_cor, aggregate_produto_cor_tamanho
from alavancas import (
    candidatos_reposicao, sugestoes_transferencia, classificar_saldao,
    detectar_alertas, LIMITES_DEFAULT,
)
from outputs import escrever_planilha, escrever_briefing


@pytest.fixture
def output_path(tmp_path):
    return tmp_path / "rotina.xlsx"


@pytest.fixture
def dados_completos(sample_csv_path):
    df = categorize(load_csv(sample_csv_path), colecao_vigente="INV26")
    agg = aggregate_produto_cor(df, hoje=datetime(2026, 4, 27))
    skutam = aggregate_produto_cor_tamanho(df)
    return {
        "df_categorizado": df,
        "df_agg": agg,
        "df_skutam": skutam,
        "reposicao": candidatos_reposicao(agg, limites=LIMITES_DEFAULT, permanente_mult=2),
        "transferencia": sugestoes_transferencia(skutam),
        "saldao": classificar_saldao(agg, dias_atencao_min=15, dias_descontinuar=60, grade_descontinuar_max=2),
        "alertas": detectar_alertas(df),
        "metricas_visao_geral": {
            "loja_total": int(agg["ESTOQUE_LOJA"].sum()),
            "ecom_total": int(agg["ESTOQUE_ECOM"].sum()),
            "matriz_total": 0,
            "valor_parado_antiga": 0,
        },
    }


def test_escrever_planilha_cria_arquivo(dados_completos, output_path):
    escrever_planilha(output_path, **dados_completos)
    assert output_path.exists()


def test_planilha_tem_5_abas_corretas(dados_completos, output_path):
    escrever_planilha(output_path, **dados_completos)
    wb = openpyxl.load_workbook(output_path)
    assert wb.sheetnames == ["SUMARIO", "REPOSICAO", "TRANSFERENCIA", "SALDAO", "ALERTAS"]


def test_aba_reposicao_colunas(dados_completos, output_path):
    escrever_planilha(output_path, **dados_completos)
    wb = openpyxl.load_workbook(output_path)
    headers = [c.value for c in wb["REPOSICAO"][1]]
    expected = ["PRODUTO", "DESC_PRODUTO", "COR", "DESC_COR", "TIPO",
                "GRUPO", "GRADE", "LINHA", "CATEGORIA",
                "ESTOQUE_LOJA", "ESTOQUE_ECOM", "ESTOQUE_TOTAL",
                "GRADE_RESTANTE", "GRADE_FURADA", "DIAS_SEM_VENDA",
                "ULTIMA_ENTRADA", "FLAG_PRIORIDADE"]
    assert headers == expected


def test_aba_transferencia_colunas(dados_completos, output_path):
    escrever_planilha(output_path, **dados_completos)
    wb = openpyxl.load_workbook(output_path)
    headers = [c.value for c in wb["TRANSFERENCIA"][1]]
    expected = ["PRODUTO", "DESC_PRODUTO", "COR", "DESC_COR", "TAMANHO",
                "LOJA_ATUAL", "ECOM_ATUAL", "MOVER", "LOJA_DEPOIS",
                "ECOM_DEPOIS", "REGRA_APLICADA"]
    assert headers == expected


def test_aba_saldao_colunas(dados_completos, output_path):
    escrever_planilha(output_path, **dados_completos)
    wb = openpyxl.load_workbook(output_path)
    headers = [c.value for c in wb["SALDAO"][1]]
    expected = ["PRODUTO", "DESC_PRODUTO", "COR", "DESC_COR", "COLECAO",
                "ESTOQUE_LOJA", "ESTOQUE_ECOM", "ESTOQUE_TOTAL",
                "GRADE_RESTANTE", "DIAS_SEM_VENDA", "VALOR_PARADO", "SUBGRUPO"]
    assert headers == expected


def test_aba_alertas_colunas(dados_completos, output_path):
    escrever_planilha(output_path, **dados_completos)
    wb = openpyxl.load_workbook(output_path)
    headers = [c.value for c in wb["ALERTAS"][1]]
    expected = ["PRODUTO", "DESC_PRODUTO", "COR", "FILIAL", "ESTOQUE", "MOTIVO_ALERTA"]
    assert headers == expected


def test_aba_sumario_tem_metricas(dados_completos, output_path):
    escrever_planilha(output_path, **dados_completos)
    wb = openpyxl.load_workbook(output_path)
    ws = wb["SUMARIO"]
    labels = []
    for row in ws.iter_rows(min_row=1, max_row=20, values_only=True):
        if row and row[0]:
            labels.append(str(row[0]).upper())
    assert any("LOJA" in l for l in labels)
    assert any("ECOM" in l for l in labels)


def test_briefing_gera_markdown(dados_completos, tmp_path):
    out = tmp_path / "rotina.md"
    escrever_briefing(out, data_execucao=datetime(2026, 4, 27),
                       top_n=15, **dados_completos)
    assert out.exists()


def test_briefing_contem_secoes(dados_completos, tmp_path):
    out = tmp_path / "rotina.md"
    escrever_briefing(out, data_execucao=datetime(2026, 4, 27),
                       top_n=15, **dados_completos)
    text = out.read_text(encoding="utf-8")
    assert "# Rotina de estoque" in text
    assert "Visão geral" in text
    assert "Reposição" in text
    assert "Transferência" in text
    assert "Saldão" in text
    assert "Alertas" in text


def test_briefing_data_no_titulo(dados_completos, tmp_path):
    out = tmp_path / "rotina.md"
    escrever_briefing(out, data_execucao=datetime(2026, 4, 27),
                       top_n=15, **dados_completos)
    text = out.read_text(encoding="utf-8")
    assert "2026-04-27" in text


def test_briefing_visao_geral_mostra_loja_e_ecom(dados_completos, tmp_path):
    out = tmp_path / "rotina.md"
    escrever_briefing(out, data_execucao=datetime(2026, 4, 27),
                       top_n=15, **dados_completos)
    text = out.read_text(encoding="utf-8")
    assert "Loja física:" in text or "**Loja física:**" in text
    assert "Ecom:" in text or "**Ecom:**" in text
