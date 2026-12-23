"""O ZIP regenerado pelo CDN com o mesmo dado não troca o arquivo local."""

from __future__ import annotations

import json
import os
import zipfile
from pathlib import Path

import httpx2
import pytest

from tse_fetcher.assinatura import NORMALIZADOR, assinatura_do_zip
from tse_fetcher.client import TseClient

_CABECALHO = '"DT_GERACAO";"HH_GERACAO";"ANO_ELEICAO";"SQ_CANDIDATO";"VR_BEM"'
_DADO = ['"2026";"10";"1000,00"', '"2026";"11";"2500,50"', '"2026";"12";"7,00"']

_DIA1 = "Mon, 14 Dec 2026 22:33:00 GMT"
_DIA2 = "Tue, 15 Dec 2026 22:33:00 GMT"
_DIA3 = "Wed, 16 Dec 2026 22:33:00 GMT"


def _zip_bytes(tmp_path: Path, linhas: list[str], dia: str, hora: str) -> bytes:
    """ZIP com um CSV (carimbo ``dia``/``hora``) e um ``leiame.pdf``."""
    corpo = [f'"{dia}";"{hora}";{linha}' for linha in linhas]
    texto = "\r\n".join([_CABECALHO, *corpo]) + "\r\n"
    caminho = tmp_path / f"_fabrica_{dia.replace('/', '-')}_{len(linhas)}.zip"
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            zipfile.ZipInfo("consulta_cand_2022_SP.csv", (2026, 12, 14, 22, 0, 0)),
            texto.encode("latin-1"),
        )
        zf.writestr(zipfile.ZipInfo("leiame.pdf"), b"%PDF-1.4 leiame")
    dados = caminho.read_bytes()
    caminho.unlink()
    return dados


class _Cdn:
    """O que o CDN serve agora: corpo e ``Last-Modified``."""

    def __init__(self, corpo: bytes, last_modified: str) -> None:
        self.corpo = corpo
        self.last_modified = last_modified
        self.gets = 0

    def servir(self, corpo: bytes, last_modified: str) -> None:
        self.corpo, self.last_modified = corpo, last_modified

    def cliente(self) -> TseClient:
        def handler(request):
            headers = {
                "Content-Length": str(len(self.corpo)),
                "Content-Type": "application/zip",
                "Last-Modified": self.last_modified,
            }
            if request.method == "HEAD":
                return httpx2.Response(200, headers=headers)
            self.gets += 1
            return httpx2.Response(200, content=self.corpo, headers=headers)

        return TseClient(attempts=1, transport=httpx2.MockTransport(handler))


def _manifesto(destino: Path) -> dict:
    return json.loads(Path(f"{destino}.manifest.json").read_text(encoding="utf-8"))


def _nomes(pasta: Path) -> list[str]:
    return sorted(p.name for p in pasta.iterdir())


def _rodada(c: TseClient, pasta: Path) -> None:
    itens, _ = c.plan_sync(["candidatos"], [2022], output_dir=pasta)
    ok, falhas = c.download_items(itens, pasta)
    assert (ok, falhas) == (1, 0)


def test_regeneracao_com_mesmo_dado_mantem_o_arquivo_local_intacto(tmp_path) -> None:
    """Outro carimbo e outra ordem, mesmo dado: bytes, sha256 e mtime não mudam."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    dia2 = _zip_bytes(tmp_path, list(reversed(_DADO)), "15/12/2026", "19:31:40")
    assert dia1 != dia2
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"

    _rodada(c, tmp_path)
    assert (c.contagem.novos, c.contagem.descartados, c.contagem.trocados) == (1, 0, 0)
    sha1 = _manifesto(destino)["sha256"]
    mtime1 = destino.stat().st_mtime_ns
    assert _manifesto(destino)["content_sha256"] == assinatura_do_zip(destino)
    assert _manifesto(destino)["normalizer"] == NORMALIZADOR

    cdn.servir(dia2, _DIA2)
    _rodada(c, tmp_path)

    assert cdn.gets == 2  # baixou de novo...
    assert destino.read_bytes() == dia1  # ...e descartou
    assert destino.stat().st_mtime_ns == mtime1
    manifesto = _manifesto(destino)
    assert manifesto["sha256"] == sha1
    assert manifesto["fetched_at"]  # a captura gravada é a da versão que ficou
    assert manifesto["verified_at"]  # mas a rodada confirmou que ela está em dia
    assert (c.contagem.novos, c.contagem.descartados, c.contagem.trocados) == (0, 1, 0)
    assert c.contagem.baixados == 1 and c.contagem.em_dia == 0
    assert _nomes(tmp_path) == [destino.name, f"{destino.name}.manifest.json"]


def test_retificacao_troca_o_arquivo_e_o_manifesto(tmp_path) -> None:
    """Dado diferente: o baixado vira o arquivo local, com a assinatura nova."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    retificado = [*_DADO[:2], '"2026";"12";"8,00"']
    dia2 = _zip_bytes(tmp_path, retificado, "15/12/2026", "19:31:40")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"
    _rodada(c, tmp_path)

    cdn.servir(dia2, _DIA2)
    _rodada(c, tmp_path)

    assert destino.read_bytes() == dia2
    manifesto = _manifesto(destino)
    assert manifesto["content_sha256"] == assinatura_do_zip(destino)
    assert (c.contagem.descartados, c.contagem.trocados) == (0, 1)
    assert _nomes(tmp_path) == [destino.name, f"{destino.name}.manifest.json"]


def test_depois_de_descartar_a_retificacao_seguinte_ainda_troca(tmp_path) -> None:
    """Dia 1 baixado, dia 2 regenerado (descartado), dia 3 retificado (trocado)."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    dia2 = _zip_bytes(tmp_path, list(reversed(_DADO)), "15/12/2026", "19:31:40")
    dia3 = _zip_bytes(tmp_path, [*_DADO[:1], '"2026";"11";"0,01"'], "16/12/2026", "1")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"
    _rodada(c, tmp_path)
    cdn.servir(dia2, _DIA2)
    _rodada(c, tmp_path)
    assert destino.read_bytes() == dia1
    cdn.servir(dia3, _DIA3)
    _rodada(c, tmp_path)
    assert destino.read_bytes() == dia3
    assert c.contagem.trocados == 1


def test_arquivo_em_dia_nao_baixa_e_conta_em_dia(tmp_path) -> None:
    """Mesmo ``Last-Modified`` e tamanho: o núcleo dispensa o download."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    _rodada(c, tmp_path)
    _rodada(c, tmp_path)
    assert cdn.gets == 1
    assert (c.contagem.em_dia, c.contagem.baixados) == (1, 0)


def test_manifesto_antigo_sem_assinatura_e_comparado_pelo_arquivo(tmp_path) -> None:
    """O arquivo gravado antes desta versão (sem ``content_sha256``) também vale."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    dia2 = _zip_bytes(tmp_path, list(reversed(_DADO)), "15/12/2026", "19:31:40")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"
    _rodada(c, tmp_path)
    caminho = Path(f"{destino}.manifest.json")
    antigo = _manifesto(destino)
    del antigo["content_sha256"], antigo["normalizer"]
    caminho.write_text(json.dumps(antigo), encoding="utf-8")

    cdn.servir(dia2, _DIA2)
    _rodada(c, tmp_path)

    assert destino.read_bytes() == dia1
    assert _manifesto(destino)["content_sha256"] == assinatura_do_zip(destino)
    assert c.contagem.descartados == 1


def test_sem_manifesto_anterior_o_baixado_fica(tmp_path) -> None:
    """Sem o manifesto do arquivo local não há como restaurá-lo: troca, como antes."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    dia2 = _zip_bytes(tmp_path, list(reversed(_DADO)), "15/12/2026", "19:31:40")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"
    _rodada(c, tmp_path)
    Path(f"{destino}.manifest.json").unlink()

    cdn.servir(dia2, _DIA2)
    _rodada(c, tmp_path)

    assert destino.read_bytes() == dia2
    assert c.contagem.trocados == 1
    assert _nomes(tmp_path) == [destino.name, f"{destino.name}.manifest.json"]


def test_sem_hardlink_o_baixado_fica(tmp_path, monkeypatch) -> None:
    """Sistema de arquivos sem ``hardlink``: nada a comparar, comportamento antigo."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    dia2 = _zip_bytes(tmp_path, list(reversed(_DADO)), "15/12/2026", "19:31:40")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"
    _rodada(c, tmp_path)

    def sem_link(*_a, **_k):
        raise OSError("hardlink não suportado")

    monkeypatch.setattr(os, "link", sem_link)
    cdn.servir(dia2, _DIA2)
    _rodada(c, tmp_path)

    assert destino.read_bytes() == dia2
    assert c.contagem.trocados == 1
    assert _nomes(tmp_path) == [destino.name, f"{destino.name}.manifest.json"]


def test_arquivo_local_ilegivel_nao_impede_a_troca(tmp_path, caplog) -> None:
    """Se a comparação não é possível, o baixado fica e o log avisa."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    dia2 = _zip_bytes(tmp_path, list(reversed(_DADO)), "15/12/2026", "19:31:40")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"
    _rodada(c, tmp_path)
    antigo = _manifesto(destino)
    del antigo["content_sha256"], antigo["normalizer"]
    Path(f"{destino}.manifest.json").write_text(json.dumps(antigo), encoding="utf-8")
    destino.write_bytes(b"lixo que nao e zip")  # o local não é mais um ZIP

    cdn.servir(dia2, _DIA2)
    with caplog.at_level("WARNING"):
        _rodada(c, tmp_path)

    assert destino.read_bytes() == dia2
    assert c.contagem.trocados == 1
    assert "sem como comparar" in caplog.text


def test_download_que_falha_nao_deixa_links_nem_mexe_no_local(tmp_path) -> None:
    """Resposta ruim: o arquivo local e o manifesto ficam, sem sobras."""
    dia1 = _zip_bytes(tmp_path, _DADO, "14/12/2026", "19:31:21")
    cdn = _Cdn(dia1, _DIA1)
    c = cdn.cliente()
    destino = tmp_path / "consulta_cand_2022.zip"
    _rodada(c, tmp_path)
    antes = (destino.read_bytes(), _manifesto(destino))

    cdn.servir(b"<html>bloqueio</html>", _DIA2)
    with pytest.raises(Exception):  # noqa: B017, PT011
        c.download("candidatos", 2022, output_dir=tmp_path)

    assert (destino.read_bytes(), _manifesto(destino)) == antes
    assert _nomes(tmp_path) == [destino.name, f"{destino.name}.manifest.json"]
