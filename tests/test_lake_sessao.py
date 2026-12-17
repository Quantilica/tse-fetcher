"""O build abre uma conexão DuckDB por dataset (e por ZIP), não uma por arquivo."""

from __future__ import annotations

import zipfile
from pathlib import Path

import duckdb
import pytest

from tse_fetcher.lake import converter

_CAND = "ano_eleicao;sg_uf;sq_candidato\n2022;{uf};{n}\n"
_VOTOS = "ano_eleicao;sg_uf;qt_votos_nominais\n2022;{uf};5\n"


def _bruto(tmp_path: Path) -> Path:
    raw = tmp_path / "raw"
    (raw / "votacao-munzona").mkdir(parents=True)
    for uf in ("RJ", "SP", "MG"):
        (
            raw / "votacao-munzona" / f"votacao_candidato_munzona_2022_{uf}.csv"
        ).write_text(_VOTOS.format(uf=uf), encoding="latin-1")
    (raw / "candidatos").mkdir()
    with zipfile.ZipFile(raw / "candidatos" / "consulta_cand_2022@1.zip", "w") as zf:
        for n, uf in enumerate(("SP", "RJ", "MG"), start=1):
            zf.writestr(f"consulta_cand_2022_{uf}.csv", _CAND.format(uf=uf, n=n))
    return raw


def test_uma_conexao_por_dataset(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw = _bruto(tmp_path)
    lake = tmp_path / "lake"
    lake.mkdir()

    conexoes: list[int] = []
    real = duckdb.connect

    def espiao(*args, **kwargs):
        conexoes.append(1)
        return real(*args, **kwargs)

    monkeypatch.setattr(duckdb, "connect", espiao)

    res = converter.convert(raw, lake)

    assert res.errors == []
    assert res.converted == 6  # 3 CSVs avulsos + 3 membros do ZIP
    # Sem sessão seriam 6 (uma por gravação); com ela, uma por dataset.
    assert len(conexoes) == 2
