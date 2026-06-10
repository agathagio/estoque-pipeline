"""Orquestrador da rotina semanal de estoque.

Uso:
    python rotina_estoque.py <caminho_csv> [--config PATH] [--output-dir PATH] [--data-execucao YYYY-MM-DD]

Lê o config (bloco yaml em markdown), processa o CSV exportado do ERP e gera
planilha xlsx + briefing markdown no diretório de saída.
"""
import argparse
import sys
from pathlib import Path
from datetime import datetime

from loader import load_csv
from categorize import categorize, FILIAL_MATRIZ, CATEGORIA_ANTIGA
from metrics import aggregate_produto_cor, aggregate_produto_cor_tamanho
from alavancas import (
    candidatos_reposicao, sugestoes_transferencia, classificar_saldao, detectar_alertas,
)
from outputs import escrever_planilha, escrever_briefing
from config import load_config


def main():
    args = _parse_args()

    csv_path = Path(args.csv).expanduser().resolve()
    if not csv_path.exists():
        sys.exit(f"erro: CSV não encontrado em {csv_path}")

    config_path = Path(args.config).expanduser().resolve()
    cfg = load_config(config_path)

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    data_execucao = (datetime.strptime(args.data_execucao, "%Y-%m-%d")
                     if args.data_execucao else datetime.now())

    # Pipeline
    print(f"Carregando {csv_path.name}...")
    df_raw = load_csv(csv_path)
    df = categorize(df_raw, colecao_vigente=cfg.colecao_vigente)
    print(f"  {len(df)} linhas, coleção vigente = {cfg.colecao_vigente}")

    df_agg = aggregate_produto_cor(df, hoje=data_execucao)
    df_skutam = aggregate_produto_cor_tamanho(df)

    reposicao = candidatos_reposicao(
        df_agg, limites=cfg.limites, permanente_mult=cfg.permanente_multiplicador,
    )
    transferencia = sugestoes_transferencia(df_skutam)
    saldao = classificar_saldao(
        df_agg,
        dias_atencao_min=cfg.saldao_dias_atencao_min,
        dias_descontinuar=cfg.saldao_dias_descontinuar,
        grade_descontinuar_max=cfg.saldao_grade_descontinuar_max,
    )
    alertas = detectar_alertas(df)

    metricas_visao_geral = {
        "loja_total": int(df_agg["ESTOQUE_LOJA"].sum()) if len(df_agg) else 0,
        "ecom_total": int(df_agg["ESTOQUE_ECOM"].sum()) if len(df_agg) else 0,
        "matriz_total": int(df[df["ESCOPO_FILIAL"] == FILIAL_MATRIZ]["ESTOQUE"].sum()),
        "valor_parado_antiga": float(
            df_agg[df_agg["CATEGORIA"] == CATEGORIA_ANTIGA]["VALOR_PARADO"].sum()
        ) if len(df_agg) else 0.0,
    }

    # Outputs
    data_str = data_execucao.strftime("%Y-%m-%d")
    xlsx_path = output_dir / f"{data_str}-rotina.xlsx"
    md_path = output_dir / f"{data_str}-rotina.md"

    escrever_planilha(
        xlsx_path,
        df_categorizado=df, df_agg=df_agg, df_skutam=df_skutam,
        reposicao=reposicao, transferencia=transferencia, saldao=saldao, alertas=alertas,
        metricas_visao_geral=metricas_visao_geral,
    )
    print(f"Planilha gerada: {xlsx_path}")

    escrever_briefing(
        md_path, data_execucao=data_execucao, top_n=cfg.top_n_briefing,
        df_categorizado=df, df_agg=df_agg, df_skutam=df_skutam,
        reposicao=reposicao, transferencia=transferencia, saldao=saldao, alertas=alertas,
        metricas_visao_geral=metricas_visao_geral,
    )
    print(f"Briefing gerado: {md_path}")

    # Resumo final
    print()
    print(f"Reposição: {len(reposicao)} candidatos")
    print(f"Transferência: {len(transferencia)} movimentações sugeridas")
    saldao_descontinuar = int((saldao['SUBGRUPO'] == 'descontinuar').sum()) if 'SUBGRUPO' in saldao.columns else 0
    saldao_atencao = int((saldao['SUBGRUPO'] == 'atencao').sum()) if 'SUBGRUPO' in saldao.columns else 0
    saldao_saudavel = int((saldao['SUBGRUPO'] == 'saudavel').sum()) if 'SUBGRUPO' in saldao.columns else 0
    print(f"Saldão: {len(saldao)} antigas (descontinuar={saldao_descontinuar}, atenção={saldao_atencao}, saudável={saldao_saudavel})")
    print(f"Alertas: {len(alertas)}")


def _parse_args():
    p = argparse.ArgumentParser(description="Weekly inventory ritual for a small omnichannel fashion retailer")
    p.add_argument("csv", help="ERP full-inventory CSV export")
    p.add_argument("--config", default="config.md", help="markdown file with yaml config block")
    p.add_argument("--output-dir", default="out", help="where to write the xlsx + briefing")
    p.add_argument("--data-execucao", help="Data de execução em YYYY-MM-DD (default: hoje)")
    return p.parse_args()


if __name__ == "__main__":
    main()
