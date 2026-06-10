"""End-to-end leve: roda o orquestrador na fixture e verifica que outputs existem."""
import pytest
import subprocess
import sys
from pathlib import Path
import shutil


def test_orchestrator_e2e(tmp_path, sample_csv_path, sample_config_path):
    # Setup: config + CSV de entrada + diretório de saída
    config_path = tmp_path / "config.md"
    shutil.copy(sample_config_path, config_path)

    in_csv = tmp_path / "ESTOQUE TOTAL.CSV"
    shutil.copy(sample_csv_path, in_csv)

    out_dir = tmp_path / "out"

    script = Path(__file__).parent.parent / "src" / "rotina_estoque.py"
    result = subprocess.run(
        [sys.executable, str(script), str(in_csv),
         "--config", str(config_path),
         "--output-dir", str(out_dir),
         "--data-execucao", "2026-04-27"],
        capture_output=True, text=True,
    )

    assert result.returncode == 0, f"stdout: {result.stdout}\nstderr: {result.stderr}"

    # Briefing existe
    assert (out_dir / "2026-04-27-rotina.md").exists()
    # Planilha existe
    assert (out_dir / "2026-04-27-rotina.xlsx").exists()


def test_orchestrator_falha_csv_inexistente(tmp_path, sample_config_path):
    """CSV inexistente -> exit code != 0."""
    config_path = tmp_path / "config.md"
    shutil.copy(sample_config_path, config_path)

    script = Path(__file__).parent.parent / "src" / "rotina_estoque.py"
    fake_csv = tmp_path / "missing.csv"
    result = subprocess.run(
        [sys.executable, str(script), str(fake_csv),
         "--config", str(config_path),
         "--output-dir", str(tmp_path / "out")],
        capture_output=True, text=True,
    )
    assert result.returncode != 0
    assert "não encontrado" in result.stderr or "não encontrado" in result.stdout
