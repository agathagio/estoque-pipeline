"""Tests for config.py — extração de parâmetros do arquivo de config."""
import pytest
from config import load_config, Config, ConfigError


def test_load_config_extracts_yaml_block(sample_config_path):
    cfg = load_config(sample_config_path)
    assert cfg.colecao_vigente == "INV26"
    assert cfg.limites["vestuario"] == 6
    assert cfg.limites["calcado"] == 3
    assert cfg.limites["bijuteria_acessorios"] == 3
    assert cfg.saldao_dias_atencao_min == 15
    assert cfg.saldao_dias_descontinuar == 60
    assert cfg.saldao_grade_descontinuar_max == 2
    assert cfg.top_n_briefing == 15
    assert cfg.permanente_multiplicador == 2


def test_load_config_returns_config_dataclass(sample_config_path):
    cfg = load_config(sample_config_path)
    assert isinstance(cfg, Config)


def test_load_config_missing_file_raises(tmp_path):
    fake = tmp_path / "nope.md"
    with pytest.raises(ConfigError, match="não encontrado"):
        load_config(fake)


def test_load_config_missing_colecao_raises(tmp_path):
    p = tmp_path / "config.md"
    p.write_text("```yaml\nLIMITES_REPOSICAO:\n  vestuario: 6\n```\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="COLECAO_VIGENTE"):
        load_config(p)


def test_load_config_no_yaml_block_raises(tmp_path):
    p = tmp_path / "config.md"
    p.write_text("# No yaml here\n\nJust plain markdown.\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="yaml"):
        load_config(p)
