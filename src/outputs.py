"""Geração de planilha xlsx + briefing markdown."""
from pathlib import Path
from datetime import datetime
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
ALERT_FILL = PatternFill(start_color="FFE5E5", end_color="FFE5E5", fill_type="solid")


def escrever_planilha(path: Path, *, df_categorizado, df_agg, df_skutam,
                       reposicao, transferencia, saldao, alertas,
                       metricas_visao_geral) -> None:
    """Gera xlsx multi-aba conforme spec."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    saldao_counts = {
        k: int((saldao["SUBGRUPO"] == k).sum()) if "SUBGRUPO" in saldao.columns else 0
        for k in ["descontinuar", "atencao", "saudavel"]
    }

    _aba_sumario(wb, metricas_visao_geral,
                 reposicao_count=len(reposicao),
                 transferencia_count=len(transferencia),
                 saldao_counts=saldao_counts,
                 alertas_count=len(alertas))
    _aba_reposicao(wb, reposicao)
    _aba_transferencia(wb, transferencia)
    _aba_saldao(wb, saldao)
    _aba_alertas(wb, alertas)

    wb.save(path)


def _write_header(ws, headers, row=1):
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col_idx, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")


def _autosize(ws):
    for col_idx, col in enumerate(ws.columns, start=1):
        max_len = 0
        for cell in col:
            v = cell.value
            if v is None:
                continue
            try:
                if pd.isna(v):
                    continue
            except (TypeError, ValueError):
                pass
            s = v.strftime("%d/%m/%Y") if isinstance(v, datetime) else str(v)
            max_len = max(max_len, len(s))
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 2, 50)


def _safe_int(value):
    """Converte valor para int, retornando None se NaN ou inválido."""
    try:
        if pd.isna(value):
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def _safe_date(value):
    """Converte valor para datetime, retornando None se NaT/NaN/None."""
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    # Converte pandas Timestamp para datetime nativo (openpyxl prefere)
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    return value


def _aba_sumario(wb, metricas, *, reposicao_count, transferencia_count, saldao_counts, alertas_count):
    ws = wb.create_sheet("SUMARIO")
    rows = [
        ("Loja física — total de peças", metricas.get("loja_total")),
        ("Ecom — total de peças", metricas.get("ecom_total")),
        ("Matriz — aguardando alocação", metricas.get("matriz_total")),
        ("Valor parado em coleção antiga (BRL)", metricas.get("valor_parado_antiga")),
        ("", ""),
        ("Candidatos a reposição", reposicao_count),
        ("Movimentações sugeridas (transferência)", transferencia_count),
        ("Saldão — descontinuar", saldao_counts.get("descontinuar", 0)),
        ("Saldão — atenção", saldao_counts.get("atencao", 0)),
        ("Saldão — saudável", saldao_counts.get("saudavel", 0)),
        ("Linhas em alertas", alertas_count),
    ]
    for r in rows:
        ws.append(r)
    _autosize(ws)


def _aba_reposicao(wb, df):
    ws = wb.create_sheet("REPOSICAO")
    headers = ["PRODUTO", "DESC_PRODUTO", "COR", "DESC_COR", "TIPO",
               "GRUPO", "GRADE", "LINHA", "CATEGORIA",
               "ESTOQUE_LOJA", "ESTOQUE_ECOM", "ESTOQUE_TOTAL",
               "GRADE_RESTANTE", "GRADE_FURADA", "DIAS_SEM_VENDA",
               "ULTIMA_ENTRADA", "FLAG_PRIORIDADE"]
    _write_header(ws, headers)
    if len(df) > 0:
        for _, r in df.iterrows():
            ws.append([
                r["PRODUTO"], r["DESC_PRODUTO"], r["COR_PRODUTO"], r["DESC_COR_PRODUTO"],
                r["TIPO_PRODUTO"], r["GRUPO_PRODUTO"], r["GRADE"], r["LINHA"], r["CATEGORIA"],
                r["ESTOQUE_LOJA"], r["ESTOQUE_ECOM"], r["ESTOQUE_TOTAL"],
                r["GRADE_RESTANTE"], r["GRADE_FURADA"], _safe_int(r["DIAS_SEM_VENDA"]),
                _safe_date(r["ULTIMA_ENTRADA"]), bool(r["FLAG_PRIORIDADE"]),
            ])
    ws.freeze_panes = "A2"
    _autosize(ws)


def _aba_transferencia(wb, df):
    ws = wb.create_sheet("TRANSFERENCIA")
    headers = ["PRODUTO", "DESC_PRODUTO", "COR", "DESC_COR", "TAMANHO",
               "LOJA_ATUAL", "ECOM_ATUAL", "MOVER", "LOJA_DEPOIS",
               "ECOM_DEPOIS", "REGRA_APLICADA"]
    _write_header(ws, headers)
    if len(df) > 0:
        for _, r in df.iterrows():
            ws.append([
                r["PRODUTO"], r["DESC_PRODUTO"], r["COR_PRODUTO"], r["DESC_COR_PRODUTO"],
                r["TAMANHO"], r["LOJA_ATUAL"], r["ECOM_ATUAL"], r["MOVER"],
                r["LOJA_DEPOIS"], r["ECOM_DEPOIS"], r["REGRA_APLICADA"],
            ])
    ws.freeze_panes = "A2"
    _autosize(ws)


def _aba_saldao(wb, df):
    ws = wb.create_sheet("SALDAO")
    headers = ["PRODUTO", "DESC_PRODUTO", "COR", "DESC_COR", "COLECAO",
               "ESTOQUE_LOJA", "ESTOQUE_ECOM", "ESTOQUE_TOTAL",
               "GRADE_RESTANTE", "DIAS_SEM_VENDA", "VALOR_PARADO", "SUBGRUPO"]
    _write_header(ws, headers)
    if len(df) > 0:
        for _, r in df.iterrows():
            ws.append([
                r["PRODUTO"], r["DESC_PRODUTO"], r["COR_PRODUTO"], r["DESC_COR_PRODUTO"],
                r["COLECAO"], r["ESTOQUE_LOJA"], r["ESTOQUE_ECOM"], r["ESTOQUE_TOTAL"],
                r["GRADE_RESTANTE"], _safe_int(r["DIAS_SEM_VENDA"]), r["VALOR_PARADO"], r["SUBGRUPO"],
            ])
        # Formato moeda na coluna 11 (VALOR_PARADO)
        for row in ws.iter_rows(min_row=2, min_col=11, max_col=11):
            for cell in row:
                cell.number_format = '#,##0.00'
    ws.freeze_panes = "A2"
    _autosize(ws)


def _aba_alertas(wb, df):
    ws = wb.create_sheet("ALERTAS")
    headers = ["PRODUTO", "DESC_PRODUTO", "COR", "FILIAL", "ESTOQUE", "MOTIVO_ALERTA"]
    _write_header(ws, headers)
    if len(df) > 0:
        for _, r in df.iterrows():
            ws.append([
                r["PRODUTO"], r["DESC_PRODUTO"], r["COR_PRODUTO"],
                r["FILIAL"], r["ESTOQUE"], r["MOTIVO_ALERTA"],
            ])
            for cell in ws[ws.max_row]:
                cell.fill = ALERT_FILL
    ws.freeze_panes = "A2"
    _autosize(ws)


def escrever_briefing(path: Path, *, data_execucao: datetime, top_n: int,
                      df_categorizado, df_agg, df_skutam,
                      reposicao, transferencia, saldao, alertas,
                      metricas_visao_geral) -> None:
    """Gera briefing markdown em estrutura fixa."""
    loja_total = metricas_visao_geral.get("loja_total", 0)
    ecom_total = metricas_visao_geral.get("ecom_total", 0)
    matriz_total = metricas_visao_geral.get("matriz_total", 0)
    valor_parado_antiga = metricas_visao_geral.get("valor_parado_antiga", 0)

    loja_pct = _pct_por_categoria(df_agg, "ESTOQUE_LOJA")
    ecom_pct = _pct_por_categoria(df_agg, "ESTOQUE_ECOM")

    md = []
    md.append(f"# Rotina de estoque — {data_execucao.strftime('%Y-%m-%d')}\n")

    md.append("## Visão geral\n")
    md.append(f"- **Loja física:** {loja_total} peças "
              f"({loja_pct['VIGENTE']:.0f}% vigente · {loja_pct['PERMANENTE']:.0f}% permanente · {loja_pct['ANTIGA']:.0f}% antiga)")
    md.append(f"- **Ecom:** {ecom_total} peças "
              f"({ecom_pct['VIGENTE']:.0f}% vigente · {ecom_pct['PERMANENTE']:.0f}% permanente · {ecom_pct['ANTIGA']:.0f}% antiga)")
    md.append(f"- **Valor parado em antiga:** {_fmt_brl(valor_parado_antiga)}")
    md.append(f"- **Aguardando alocação na matriz:** {matriz_total} peças\n")

    # Reposição
    n_repo = min(top_n, len(reposicao))
    md.append(f"## 🔄 Reposição — top {n_repo}\n")
    if len(reposicao) > 0:
        md.append(_tabela_reposicao(reposicao.head(top_n)))
    else:
        md.append("_Nenhum candidato._\n")
    md.append("**Ação:** encaminhar pra estilo/produção avaliar\n")

    # Transferência
    total_pecas_mover = int(transferencia["MOVER"].sum()) if len(transferencia) else 0
    md.append(f"## 📦 Transferência ecom → loja física — {len(transferencia)} SKUs, {total_pecas_mover} peças\n")
    if len(transferencia) > 0:
        md.append(_tabela_transferencia(transferencia.head(top_n)))
    else:
        md.append("_Nenhuma movimentação sugerida._\n")
    md.append("**Ação:** combinar movimentação com expedição\n")

    # Saldão
    sub_counts = {
        k: int((saldao["SUBGRUPO"] == k).sum()) if "SUBGRUPO" in saldao.columns else 0
        for k in ["descontinuar", "atencao", "saudavel"]
    }
    sub_valor = {
        k: float(saldao[saldao["SUBGRUPO"] == k]["VALOR_PARADO"].sum()) if "SUBGRUPO" in saldao.columns else 0.0
        for k in sub_counts
    }

    md.append("## 💸 Saldão\n")
    md.append(f"- **Saudável:** {sub_counts['saudavel']} SKUs · {_fmt_brl(sub_valor['saudavel'])}")
    md.append(f"- **Atenção:** {sub_counts['atencao']} SKUs · {_fmt_brl(sub_valor['atencao'])}")
    md.append(f"- **Descontinuar:** {sub_counts['descontinuar']} SKUs · {_fmt_brl(sub_valor['descontinuar'])}\n")

    if sub_counts["atencao"] > 0:
        md.append(f"### Top {min(top_n, sub_counts['atencao'])} em atenção\n")
        atencao_df = saldao[saldao["SUBGRUPO"] == "atencao"].head(top_n)
        md.append(_tabela_saldao(atencao_df))
    if sub_counts["descontinuar"] > 0:
        md.append(f"### Top {min(top_n, sub_counts['descontinuar'])} candidatos a descontinuar\n")
        desc_df = saldao[saldao["SUBGRUPO"] == "descontinuar"].head(top_n)
        md.append(_tabela_saldao(desc_df))
    md.append("**Ação:** revisar candidatos a descontinuar; decidir destino\n")

    # Alertas
    md.append("## ⚠️ Alertas\n")
    if len(alertas) > 0:
        counts = alertas["MOTIVO_ALERTA"].value_counts().to_dict()
        for motivo, c in counts.items():
            md.append(f"- **{motivo}:** {c} linha(s)")
        md.append("")
        md.append(_tabela_alertas(alertas.head(top_n)))
    else:
        md.append("_Nenhum alerta._\n")

    path.write_text("\n".join(md), encoding="utf-8")


def _pct_por_categoria(df_agg, col_estoque):
    if len(df_agg) == 0 or df_agg[col_estoque].sum() == 0:
        return {"VIGENTE": 0, "PERMANENTE": 0, "ANTIGA": 0}
    total = df_agg[col_estoque].sum()
    pcts = {}
    for cat in ["VIGENTE", "PERMANENTE", "ANTIGA"]:
        pcts[cat] = 100 * df_agg[df_agg["CATEGORIA"] == cat][col_estoque].sum() / total
    return pcts


def _fmt_brl(value):
    """Formata valor como BRL X.XXX,XX (separadores no formato brasileiro)."""
    s = f"BRL {value:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _tabela_reposicao(df):
    lines = ["| Produto | Nome | Cor | Tipo | Estoque | Grade | Dias s/ venda | Motivo |"]
    lines.append("|---|---|---|---|---|---|---|---|")
    for _, r in df.iterrows():
        if r.get("FLAG_PRIORIDADE"):
            motivo = "PERMANENTE"
        elif r.get("GRADE_FURADA", 0) >= 2:
            motivo = "GRADE FURADA"
        else:
            motivo = "ESTOQUE BAIXO"
        try:
            dias = "—" if pd.isna(r["DIAS_SEM_VENDA"]) else int(r["DIAS_SEM_VENDA"])
        except (TypeError, ValueError):
            dias = "—"
        lines.append(
            f"| {r['PRODUTO']} | {r['DESC_PRODUTO']} | {r['DESC_COR_PRODUTO']} | {r['TIPO_PRODUTO']} "
            f"| {r['ESTOQUE_TOTAL']} ({r['ESTOQUE_LOJA']}L+{r['ESTOQUE_ECOM']}E) "
            f"| {r['GRADE_RESTANTE']}/{r['GRADE_RESTANTE']+r['GRADE_FURADA']} "
            f"| {dias} | {motivo} |"
        )
    lines.append("")
    return "\n".join(lines)


def _tabela_transferencia(df):
    lines = ["| Produto | Nome | Cor | Tamanho | Loja | Ecom | Mover | Regra |"]
    lines.append("|---|---|---|---|---|---|---|---|")
    for _, r in df.iterrows():
        lines.append(
            f"| {r['PRODUTO']} | {r['DESC_PRODUTO']} | {r['DESC_COR_PRODUTO']} | {r['TAMANHO']} "
            f"| {r['LOJA_ATUAL']} | {r['ECOM_ATUAL']} | {r['MOVER']} | {r['REGRA_APLICADA']} |"
        )
    lines.append("")
    return "\n".join(lines)


def _tabela_saldao(df):
    lines = ["| Produto | Nome | Cor | Coleção | Estoque | Grade | Dias | Valor parado |"]
    lines.append("|---|---|---|---|---|---|---|---|")
    for _, r in df.iterrows():
        try:
            dias = "—" if pd.isna(r["DIAS_SEM_VENDA"]) else int(r["DIAS_SEM_VENDA"])
        except (TypeError, ValueError):
            dias = "—"
        valor = _fmt_brl(r["VALOR_PARADO"])
        lines.append(
            f"| {r['PRODUTO']} | {r['DESC_PRODUTO']} | {r['DESC_COR_PRODUTO']} | {r['COLECAO']} "
            f"| {r['ESTOQUE_TOTAL']} | {r['GRADE_RESTANTE']} | {dias} | {valor} |"
        )
    lines.append("")
    return "\n".join(lines)


def _tabela_alertas(df):
    lines = ["| Produto | Nome | Cor | Filial | Estoque | Motivo |"]
    lines.append("|---|---|---|---|---|---|")
    for _, r in df.iterrows():
        lines.append(
            f"| {r['PRODUTO']} | {r['DESC_PRODUTO']} | {r['DESC_COR_PRODUTO']} | {r['FILIAL']} "
            f"| {r['ESTOQUE']} | {r['MOTIVO_ALERTA']} |"
        )
    lines.append("")
    return "\n".join(lines)
