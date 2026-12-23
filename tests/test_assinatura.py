"""Assinatura de conteúdo do ZIP do TSE: ignora o carimbo de geração e a ordem."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from tse_fetcher.assinatura import assinatura_do_zip

_CABECALHO = '"DT_GERACAO";"HH_GERACAO";"ANO_ELEICAO";"SQ_CANDIDATO";"VR_BEM"'
_LINHAS = [
    ('"2026";"10";"1000,00"'),
    ('"2026";"11";"2500,50"'),
    ('"2026";"12";"300000,00"'),
    ('"2026";"12";"300000,00"'),  # linha repetida de propósito
]


def _csv(linhas: list[str], *, data: str = "09/12/2026", hora: str = "19:31:21") -> str:
    corpo = [f'"{data}";"{hora}";{linha}' for linha in linhas]
    return "\r\n".join([_CABECALHO, *corpo]) + "\r\n"


def _zip(
    tmp_path: Path,
    nome: str,
    *,
    csvs: dict[str, str] | None = None,
    leiame: bytes = b"%PDF-1.4 leiame",
    data_do_membro: tuple[int, int, int, int, int, int] = (2026, 12, 9, 22, 32, 20),
) -> Path:
    csvs = csvs if csvs is not None else {"bem_candidato_2026_AC.csv": _csv(_LINHAS)}
    caminho = tmp_path / nome
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as zf:
        for membro, texto in csvs.items():
            info = zipfile.ZipInfo(membro, date_time=data_do_membro)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, texto.encode("latin-1"))
        info = zipfile.ZipInfo("leiame.pdf", date_time=data_do_membro)
        zf.writestr(info, leiame)
    return caminho


def test_regeneracao_com_outro_carimbo_e_outra_ordem_tem_a_mesma_assinatura(
    tmp_path,
) -> None:
    """Outra data/hora de geração, linhas embaralhadas e membros com outras datas."""
    ontem = _zip(tmp_path, "ontem.zip")
    embaralhadas = [_LINHAS[2], _LINHAS[0], _LINHAS[3], _LINHAS[1]]
    hoje = _zip(
        tmp_path,
        "hoje.zip",
        csvs={
            "bem_candidato_2026_AC.csv": _csv(
                embaralhadas, data="10/12/2026", hora="19:31:31"
            )
        },
        data_do_membro=(2026, 12, 10, 22, 33, 4),
    )
    assert ontem.read_bytes() != hoje.read_bytes()
    assert assinatura_do_zip(ontem) == assinatura_do_zip(hoje)


@pytest.mark.parametrize(
    "linhas",
    [
        [*_LINHAS[:2], '"2026";"12";"300001,00"', _LINHAS[3]],  # valor retificado
        _LINHAS[:3],  # linha repetida a menos
        [*_LINHAS, '"2026";"13";"1,00"'],  # linha a mais
        [*_LINHAS[:3], _LINHAS[0]],  # outra linha no lugar da repetida
    ],
    ids=["valor-retificado", "linha-a-menos", "linha-a-mais", "outra-linha"],
)
def test_mudanca_de_dado_muda_a_assinatura(tmp_path, linhas: list[str]) -> None:
    """Retificação, inclusão ou exclusão de linha troca a assinatura."""
    base = _zip(tmp_path, "base.zip")
    mudado = _zip(
        tmp_path,
        "mudado.zip",
        csvs={"bem_candidato_2026_AC.csv": _csv(linhas, data="10/12/2026")},
    )
    assert assinatura_do_zip(base) != assinatura_do_zip(mudado)


def test_mudanca_de_cabecalho_nome_ou_membro_muda_a_assinatura(tmp_path) -> None:
    """Cabeçalho, nome de membro, membro a mais e o leiame entram na assinatura."""
    base = assinatura_do_zip(_zip(tmp_path, "base.zip"))
    texto = _csv(_LINHAS).replace("VR_BEM", "VR_BEM2")
    assert base != assinatura_do_zip(
        _zip(tmp_path, "cab.zip", csvs={"bem_candidato_2026_AC.csv": texto})
    )
    assert base != assinatura_do_zip(
        _zip(tmp_path, "nome.zip", csvs={"bem_candidato_2026_AL.csv": _csv(_LINHAS)})
    )
    assert base != assinatura_do_zip(
        _zip(
            tmp_path,
            "mais.zip",
            csvs={
                "bem_candidato_2026_AC.csv": _csv(_LINHAS),
                "bem_candidato_2026_AL.csv": _csv(_LINHAS),
            },
        )
    )
    assert base != assinatura_do_zip(
        _zip(tmp_path, "leiame.zip", leiame=b"%PDF-1.4 outro leiame")
    )


def test_csv_sem_as_colunas_de_geracao_compara_a_linha_inteira(tmp_path) -> None:
    """Sem ``DT_GERACAO``/``HH_GERACAO`` no cabeçalho, nada é ignorado."""

    def com(data: str) -> str:
        return f'"ANO";"VALOR"\r\n"{data}";"1"\r\n"2026";"2"\r\n'

    uma = _zip(tmp_path, "a.zip", csvs={"x.csv": com("2026")})
    outra = _zip(tmp_path, "b.zip", csvs={"x.csv": com("2025")})
    mesma = _zip(tmp_path, "c.zip", csvs={"x.csv": com("2026")})
    assert assinatura_do_zip(uma) != assinatura_do_zip(outra)
    assert assinatura_do_zip(uma) == assinatura_do_zip(mesma)


def test_zip_invalido_levanta_bad_zip_file(tmp_path) -> None:
    """O que não é ZIP não ganha assinatura (quem chama mantém o baixado)."""
    ruim = tmp_path / "ruim.zip"
    ruim.write_bytes(b"<html>bloqueio</html>")
    with pytest.raises(zipfile.BadZipFile):
        assinatura_do_zip(ruim)


def test_csv_maior_que_um_bloco_e_sem_quebra_final(tmp_path) -> None:
    """A leitura em blocos não perde nem duplica linha na fronteira do bloco."""
    linhas = [f'"{i}";"valor {i}"' for i in range(60_000)]
    texto = _csv(linhas).rstrip("\r\n")  # sem quebra de linha no fim
    assert len(texto) > 2 * (1 << 20)
    grande = _zip(tmp_path, "grande.zip", csvs={"x.csv": texto})
    igual = _zip(
        tmp_path,
        "igual.zip",
        csvs={"x.csv": _csv(list(reversed(linhas)), data="10/12/2026").rstrip("\r\n")},
    )
    assert assinatura_do_zip(grande) == assinatura_do_zip(igual)
    menos = _zip(
        tmp_path, "menos.zip", csvs={"x.csv": _csv(linhas[:-1]).rstrip("\r\n")}
    )
    assert assinatura_do_zip(grande) != assinatura_do_zip(menos)
