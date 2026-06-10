"""Fixtures pytest compartilhadas."""
import sys
import pytest
from pathlib import Path

# Adiciona src/ ao sys.path pra que testes possam importar loader, etc.
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_csv_path():
    return FIXTURES_DIR / "sample_estoque_total.csv"


@pytest.fixture
def sample_config_path():
    return FIXTURES_DIR / "sample_config.md"


@pytest.fixture
def hoje():
    """Data fixa para testes determinísticos (alinhada com build_sample.py)."""
    from datetime import datetime
    return datetime(2026, 4, 27)
