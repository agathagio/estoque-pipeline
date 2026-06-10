"""Lê configuração de um arquivo markdown com bloco yaml."""
from dataclasses import dataclass
from pathlib import Path
import re

import yaml


class ConfigError(ValueError):
    pass


@dataclass
class Config:
    colecao_vigente: str
    limites: dict
    saldao_dias_atencao_min: int
    saldao_dias_descontinuar: int
    saldao_grade_descontinuar_max: int
    top_n_briefing: int
    permanente_multiplicador: int


def load_config(path: Path) -> Config:
    path = Path(path)
    if not path.exists():
        raise ConfigError(f"arquivo de config não encontrado em {path}")

    text = path.read_text(encoding="utf-8")
    yaml_block = _extract_yaml_block(text)
    if yaml_block is None:
        raise ConfigError(f"Bloco yaml não encontrado em {path}")

    data = yaml.safe_load(yaml_block) or {}
    return _parse_config(data)


def _extract_yaml_block(text: str) -> str | None:
    """Extrai conteúdo do primeiro bloco ```yaml ... ``` no markdown."""
    m = re.search(r"```ya?ml\s*\n(.*?)\n```", text, re.DOTALL)
    return m.group(1) if m else None


def _parse_config(data: dict) -> Config:
    if "COLECAO_VIGENTE" not in data:
        raise ConfigError("COLECAO_VIGENTE não definido no arquivo de config")
    return Config(
        colecao_vigente=str(data["COLECAO_VIGENTE"]),
        limites=data.get("LIMITES_REPOSICAO", {"vestuario": 6, "calcado": 3, "bijuteria_acessorios": 3}),
        saldao_dias_atencao_min=int(data.get("SALDAO_DIAS_ATENCAO_MIN", 15)),
        saldao_dias_descontinuar=int(data.get("SALDAO_DIAS_DESCONTINUAR", 60)),
        saldao_grade_descontinuar_max=int(data.get("SALDAO_GRADE_DESCONTINUAR_MAX", 2)),
        top_n_briefing=int(data.get("TOP_N_BRIEFING", 15)),
        permanente_multiplicador=int(data.get("PERMANENTE_MULTIPLICADOR", 2)),
    )
