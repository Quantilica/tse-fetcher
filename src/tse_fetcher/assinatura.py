"""Assinatura de conteúdo de um ZIP do TSE: o dado, sem o carimbo de geração.

O CDN do TSE regenera os ZIPs dos anos recentes toda noite: as colunas
``DT_GERACAO`` e ``HH_GERACAO`` (as duas primeiras de todo CSV) levam a data e a
hora da geração e as linhas saem em outra ordem. Os bytes mudam e o dado não. A
assinatura abaixo ignora essas duas colunas e a ordem das linhas; um ZIP cujas
linhas, cabeçalho e demais membros são os mesmos tem a mesma assinatura.
"""

from __future__ import annotations

import hashlib
import zipfile
from collections.abc import Iterator
from pathlib import Path

__all__ = ["NORMALIZADOR", "assinatura_do_zip"]

# Gravado em ``normalizer`` ao lado de ``content_sha256`` no manifesto: uma
# assinatura só se compara com outra feita pela mesma regra.
NORMALIZADOR = "tse-zip-v1;ignora=dt_geracao,hh_geracao;linhas=sem-ordem"

_CABECALHO_COM_GERACAO = b'"DT_GERACAO";"HH_GERACAO";'
_BLOCO = 1 << 20
_MODULO = 1 << 128


def _pedacos(membro) -> Iterator[bytes]:  # noqa: ANN001
    """Blocos do membro que terminam em quebra de linha (o último, no fim)."""
    resto = b""
    while True:
        bloco = membro.read(_BLOCO)
        if not bloco:
            if resto:
                yield resto
            return
        dados = resto + bloco
        corte = dados.rfind(b"\n") + 1
        if corte:
            yield dados[:corte]
            resto = dados[corte:]
        else:
            resto = dados


def _assinatura_csv(membro) -> str:  # noqa: ANN001
    """Assinatura de um CSV: cabeçalho exato e multiconjunto das linhas.

    O fim de linha (``\\r\\n`` ou ``\\n``) não conta.

    Cada linha (sem as duas colunas de geração, quando o cabeçalho as declara)
    entra pelo seu blake2b de 128 bits; as impressões somam-se módulo 2**128,
    de modo que a ordem das linhas não conta e uma linha repetida conta duas
    vezes.
    """
    cabecalho = b""
    sem_carimbo = False
    primeiro = True
    linhas = 0
    soma = 0
    for pedaco in _pedacos(membro):
        if primeiro:
            primeiro = False
            fim = pedaco.find(b"\n") + 1 or len(pedaco)
            cabecalho, pedaco = pedaco[:fim], pedaco[fim:]
            sem_carimbo = cabecalho.startswith(_CABECALHO_COM_GERACAO)
        partes = pedaco.split(b"\n")
        if partes and partes[-1] == b"":
            partes.pop()
        linhas += len(partes)
        for parte in partes:
            if parte.endswith(b"\r"):
                parte = parte[:-1]
            if sem_carimbo:
                # Tira os dois primeiros campos (``"dd/mm/aaaa";"hh:mm:ss";``).
                parte = parte[parte.find(b";", parte.find(b";") + 1) + 1 :]
            soma += int.from_bytes(
                hashlib.blake2b(parte, digest_size=16).digest(), "little"
            )
    resumo = hashlib.sha256(cabecalho.rstrip(b"\r\n"))
    resumo.update(f"|{int(sem_carimbo)}|{linhas}|{soma % _MODULO:032x}".encode())
    return resumo.hexdigest()


def assinatura_do_zip(caminho: Path | str) -> str:
    """SHA-256 do conteúdo de um ZIP do TSE, sem as colunas de geração.

    Cada CSV entra pelo nome e pela assinatura das suas linhas; qualquer outro
    membro (``leiame.pdf``), pelo nome, tamanho e CRC-32. Um nome, uma linha ou
    um membro a mais ou a menos muda a assinatura. Só não a muda: os valores de
    ``DT_GERACAO``/``HH_GERACAO``, a ordem das linhas, a ordem e os carimbos de
    data dos membros e a compressão.

    Args:
        caminho (Path | str): O ZIP.

    Returns:
        str: SHA-256 hexadecimal.

    Raises:
        zipfile.BadZipFile: ZIP inválido ou membro com CRC-32 que não confere.
        OSError: Arquivo ilegível.
    """
    entradas: list[str] = []
    with zipfile.ZipFile(caminho) as zf:
        for info in sorted(zf.infolist(), key=lambda i: i.filename):
            if info.is_dir():
                continue
            if info.filename.lower().endswith(".csv"):
                with zf.open(info) as membro:
                    entradas.append(f"csv\0{info.filename}\0{_assinatura_csv(membro)}")
            else:
                entradas.append(
                    f"raw\0{info.filename}\0{info.file_size}\0{info.CRC:08x}"
                )
    return hashlib.sha256("\n".join(entradas).encode()).hexdigest()
