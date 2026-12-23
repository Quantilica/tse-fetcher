"""Cliente HTTP para o CDN de estatísticas eleitorais do TSE."""

from __future__ import annotations

import contextlib
import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from quantilica.core.files import write_text_atomic
from quantilica.core.http import HttpClient, is_remote_more_recent
from quantilica.core.logging import get_logger
from quantilica.core.manifests import manifest_sidecar_path, mark_sidecar_verified

from .assinatura import NORMALIZADOR, assinatura_do_zip
from .constants import (
    ALIASES,
    BASE_URL,
    DATASETS,
    DEFAULT_OUTPUT,
    ELECTION_YEARS,
    PRODUCER,
    SOURCE_ID,
    UFS,
    DatasetSpec,
)

DONE_CALLBACK = Callable[[str, str], None]

logger = get_logger(__name__)

# Tamanho máximo da mensagem da causa de uma falha, em log e resumo.
_MAX_CAUSE_CHARS = 300

__all__ = ["DONE_CALLBACK", "ContagemDeDownloads", "SyncPlanItem", "TseClient"]


@dataclass(frozen=True)
class SyncPlanItem:
    """Item de um plano de sincronização (pré-visualização de download)."""

    dataset: str
    dataset_name: str
    ano: int
    uf: str | None
    filename: str
    url: str
    target: Path


@dataclass
class ContagemDeDownloads:
    """O que aconteceu com cada arquivo da última rodada de ``download_items``.

    Attributes:
        em_dia (int): O frescor dispensou o download.
        novos (int): Não havia arquivo local; o baixado ficou.
        trocados (int): O conteúdo mudou; o baixado substituiu o anterior.
        descartados (int): O TSE regenerou o ZIP com o mesmo conteúdo; o baixado
            foi descartado e o arquivo anterior ficou intacto.
    """

    em_dia: int = 0
    novos: int = 0
    trocados: int = 0
    descartados: int = 0

    @property
    def baixados(self) -> int:
        """Arquivos que foram de fato transferidos do CDN."""
        return self.novos + self.trocados + self.descartados


class _Anterior:
    """O arquivo (e o manifesto) que um download pode substituir.

    Um ``hardlink`` guarda os dois antes do download: o núcleo troca o destino por
    um arquivo novo (outro inode) e os links seguem apontando para o antigo, que
    volta ao lugar, byte a byte, se o novo trouxer o mesmo conteúdo. Sem
    ``hardlink`` no sistema de arquivos, ou sem manifesto, não há o que comparar.

    Attributes:
        existia (bool): Havia arquivo no destino.
        guardado (bool): O arquivo e o manifesto estão guardados para comparar.
    """

    def __init__(self, destino: Path) -> None:
        self.destino = destino
        self.manifesto = manifest_sidecar_path(destino)
        self.arquivo_guardado = destino.with_name(f".{destino.name}.anterior")
        self.manifesto_guardado = destino.with_name(f".{self.manifesto.name}.anterior")
        self.existia = destino.is_file()
        self.guardado = False
        self._soltar_links()  # sobra de uma rodada interrompida
        if not self.existia:
            return
        self._stat = destino.stat()
        try:
            os.link(destino, self.arquivo_guardado)
            os.link(self.manifesto, self.manifesto_guardado)
        except OSError as exc:
            logger.debug("Sem como guardar %s para comparar: %s", destino.name, exc)
            self._soltar_links()
            return
        self.guardado = True

    def _soltar_links(self) -> None:
        for link in (self.arquivo_guardado, self.manifesto_guardado):
            with contextlib.suppress(OSError):
                link.unlink()

    def soltar(self) -> None:
        """Remove os links (nunca o arquivo nem o manifesto do destino)."""
        self._soltar_links()

    def foi_trocado(self) -> bool:
        """O núcleo pôs outro arquivo no destino?"""
        try:
            return not os.path.samestat(self._stat, self.destino.stat())
        except OSError:
            return True

    def assinatura(self) -> str:
        """Assinatura de conteúdo do arquivo anterior (do manifesto ou calculada)."""
        payload = json.loads(self.manifesto_guardado.read_text(encoding="utf-8"))
        gravada = payload.get("content_sha256")
        if gravada and payload.get("normalizer") == NORMALIZADOR:
            return str(gravada)
        return assinatura_do_zip(self.arquivo_guardado)

    def restaurar(self) -> None:
        """Devolve ao destino o arquivo e o manifesto anteriores."""
        os.replace(self.arquivo_guardado, self.destino)
        os.replace(self.manifesto_guardado, self.manifesto)


def _gravar_assinatura(destino: Path, assinatura: str) -> None:
    """Grava ``content_sha256``/``normalizer`` no manifesto, sem mexer no resto."""
    manifesto = manifest_sidecar_path(destino)
    payload = json.loads(manifesto.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        return
    payload["content_sha256"] = assinatura
    payload["normalizer"] = NORMALIZADOR
    original = manifesto.stat()
    write_text_atomic(
        manifesto, json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
    )
    with contextlib.suppress(OSError):
        os.utime(manifesto, ns=(original.st_atime_ns, original.st_mtime_ns))


class TseClient:
    """Cliente para download de datasets do ODSele (TSE)."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: float = 120.0,
        attempts: int = 3,
        transport=None,
        http: HttpClient | None = None,
    ) -> None:
        """Inicializar o cliente.

        Args:
            base_url (str): URL base do CDN do TSE.
            timeout (float): Timeout das requisições em segundos.
            attempts (int): Número de tentativas por requisição.
            transport (httpx2.BaseTransport | None): Transporte customizado
                (usado em testes). Defaults to None.
            http (HttpClient | None): Cliente HTTP pronto (o do host, que
                respeita ``QUANTILICA_HTTP_*`` e ``QUANTILICA_SSL_VERIFY``).
                Quando informado, ``timeout``, ``attempts`` e ``transport``
                são ignorados. Defaults to None.
        """
        self.base_url = base_url.rstrip("/")
        self.http = http or HttpClient(
            timeout=timeout, attempts=attempts, transport=transport
        )
        # Falhas do último ``download_items``/``sync``: (arquivo, causa).
        self.failures: list[tuple[str, str]] = []
        # Destino de cada arquivo do último ``download_items``/``sync``.
        self.contagem = ContagemDeDownloads()
        # Contador opcional de transferências (``quantilica.cli.summary``:
        # ``track``/``succeeded``/``failed``); o plugin o liga para o resumo.
        self.stats: Any = None

    def list_datasets(self) -> list[DatasetSpec]:
        """Listar os datasets suportados.

        Returns:
            list[DatasetSpec]: Especificações disponíveis.
        """
        return sorted(DATASETS.values(), key=lambda spec: spec.key)

    def get_dataset(self, dataset: str) -> DatasetSpec:
        """Resolver um dataset pelo nome canônico.

        Args:
            dataset (str): Nome canônico do dataset (ex: 'candidatos').

        Returns:
            DatasetSpec: A especificação correspondente.

        Raises:
            ValueError: Se o dataset não existir.
        """
        key = ALIASES.get(dataset, dataset)
        spec = DATASETS.get(key)
        if spec is None:
            known = ", ".join(sorted(DATASETS))
            msg = f"Dataset desconhecido: {dataset!r}. Suportados: {known}"
            raise ValueError(msg)
        return spec

    def get_download_url(self, dataset: str, ano: int, uf: str | None = None) -> str:
        """Montar a URL de download de um dataset.

        Args:
            dataset (str): Nome canônico do dataset.
            ano (int): Ano eleitoral.
            uf (str | None): Sigla da UF (apenas para datasets per_uf).
                Defaults to None.

        Returns:
            str: URL de download do arquivo ZIP.

        Raises:
            ValueError: Se dataset, ano ou UF forem inválidos.
        """
        spec = self.get_dataset(dataset)
        _validar_ano(spec, ano)
        _validar_uf(uf)
        if uf is not None and not spec.per_uf:
            msg = f"Dataset {dataset!r} não aceita UF (arquivo nacional único)."
            raise ValueError(msg)
        filename = _filename(spec, ano, uf)
        remote_dir = spec.path or spec.prefix
        return f"{self.base_url}/{remote_dir}/{filename}"

    def download(
        self,
        dataset: str,
        ano: int,
        uf: str | None = None,
        output_dir: Path | str = DEFAULT_OUTPUT,
        force: bool = False,
        progress: Callable[[int, int], None] | None = None,
    ) -> Path:
        """Baixar um dataset com verificação de frescor e manifest SHA-256.

        Gravação atômica com sidecar de proveniência SHA-256 via
        ``HttpClient.download_with_manifest``: o corpo vai para um temporário,
        é conferido como ZIP (rejeita HTML com status 200, bloqueio e resposta
        truncada) e só então substitui o destino, de modo que uma resposta
        ruim nunca apaga o arquivo bom que já estava lá.

        Args:
            dataset (str): Nome canônico do dataset.
            ano (int): Ano eleitoral.
            uf (str | None): Sigla da UF (datasets per_uf). Defaults to None.
            output_dir (Path | str): Diretório de saída. Defaults to "/data/tse".
            force (bool): Baixar mesmo se o arquivo local estiver fresco.
            progress (Callable | None): Callback ``(baixado, total)`` repassado
                ao cliente HTTP. Defaults to None.

        Returns:
            Path: Caminho do arquivo gravado.

        Raises:
            ValueError: Se dataset/ano/UF forem inválidos.
            StorageError: Se o conteúdo recebido não for um ZIP válido.
        """
        spec = self.get_dataset(dataset)
        url = self.get_download_url(dataset, ano, uf)
        suffix = f"_{uf}" if uf else ""
        dataset_id = f"{spec.key}_{ano}{suffix}"
        target = Path(output_dir) / _filename(spec, ano, uf)
        anterior = _Anterior(target)
        try:
            caminho = self.http.download_with_manifest(
                url,
                target,
                source_id=SOURCE_ID,
                dataset_id=dataset_id,
                producer=PRODUCER,
                force=force,
                progress=progress,
                expected_format="zip",
            )
            self._conciliar(target, anterior)
        finally:
            anterior.soltar()
        return caminho

    def _conciliar(self, destino: Path, anterior: _Anterior) -> None:
        """Decide o destino do ZIP baixado: fica, ou o anterior é mantido.

        O CDN regenera os ZIPs dos anos recentes toda noite, com outros bytes e o
        mesmo dado (carimbo ``DT_GERACAO``/``HH_GERACAO`` e ordem das linhas). Se
        a assinatura de conteúdo do baixado é a do arquivo que já estava no disco,
        o baixado é descartado e o anterior volta ao lugar, com os mesmos bytes e,
        portanto, o mesmo sha256: nenhuma versão nova para quem versiona por sha.
        Qualquer dúvida (sem anterior, sem manifesto, ZIP ilegível) mantém o
        baixado, como antes.
        """
        if not destino.is_file():
            return
        if not anterior.existia:
            self._registrar_assinatura(destino)
            self.contagem.novos += 1
            return
        if not anterior.foi_trocado():
            self.contagem.em_dia += 1
            return
        if not anterior.guardado:
            self._registrar_assinatura(destino)
            self.contagem.trocados += 1
            return
        try:
            nova = assinatura_do_zip(destino)
            igual = nova == anterior.assinatura()
        except Exception as exc:  # qualquer tropeço: o baixado fica, como antes
            logger.warning(
                "%s: sem como comparar o conteúdo com o do arquivo local (%s); "
                "o baixado fica",
                destino.name,
                _causa(exc),
            )
            self.contagem.trocados += 1
            return
        if not igual:
            self._registrar_assinatura(destino, nova)
            self.contagem.trocados += 1
            return
        anterior.restaurar()
        self._registrar_assinatura(destino, nova)
        mark_sidecar_verified(destino)
        self.contagem.descartados += 1
        logger.info(
            "%s: conteúdo igual ao do arquivo local; o baixado foi descartado",
            destino.name,
        )

    @staticmethod
    def _registrar_assinatura(destino: Path, assinatura: str | None = None) -> None:
        """Grava a assinatura no manifesto (calculando-a se faltar).

        Falhar aqui nunca falha o download: sem a assinatura gravada, a próxima
        comparação a calcula do arquivo.
        """
        try:
            if assinatura is None:
                assinatura = assinatura_do_zip(destino)
            _gravar_assinatura(destino, assinatura)
        except Exception as exc:
            logger.warning(
                "%s: assinatura de conteúdo não gravada no manifesto (%s)",
                destino.name,
                _causa(exc),
            )

    def plan_sync(
        self,
        datasets: list[str],
        anos: list[int],
        output_dir: Path | str = DEFAULT_OUTPUT,
    ) -> tuple[list[SyncPlanItem], int]:
        """Planejar a sincronização sem tocar na rede ou gravar em disco.

        Calcula a lista ordenada de arquivos elegíveis e a contagem de
        pares (dataset, ano) ignorados — fora dos anos eleitorais ou
        anteriores ao primeiro ano coberto pelo dataset. Aliases legados
        (ex: ``receitas``) são resolvidos e deduplicados no mesmo plano.

        Args:
            datasets (list[str]): Nomes canônicos de datasets (ou aliases).

        Returns:
            tuple[list[SyncPlanItem], int]: Itens planejados e pares
                ignorados.

        Raises:
            ValueError: Se algum dataset for desconhecido.
        """
        specs: dict[str, DatasetSpec] = {}
        for dataset in datasets:
            spec = self.get_dataset(dataset)
            specs[spec.key] = spec  # aliases legados → dedup por chave real

        items: list[SyncPlanItem] = []
        skipped = 0
        output = Path(output_dir)
        for spec in specs.values():
            for ano in anos:
                if ano not in ELECTION_YEARS or ano < spec.first_year:
                    skipped += 1
                    continue
                if spec.per_uf:
                    items.extend(_plan_item(self, spec, ano, uf, output) for uf in UFS)
                else:
                    items.append(_plan_item(self, spec, ano, None, output))
        return items, skipped

    def sync(
        self,
        datasets: list[str],
        anos: list[int],
        output_dir: Path | str = DEFAULT_OUTPUT,
        force: bool = False,
        on_done: DONE_CALLBACK | None = None,
        dry_run: bool = False,
    ) -> tuple[int, int, int]:
        """Baixar vários datasets/anos com tolerância a falhas por item.

        Valida os datasets antes de iniciar (dataset desconhecido aborta).
        Anos fora da cobertura eleitoral do dataset são filtrados e
        reportados como ``skipped``; falhas de rede em um arquivo não
        interrompem o restante.

        Args:
            datasets (list[str]): Nomes canônicos de datasets.
            anos (list[int]): Anos eleitorais desejados.
            output_dir (Path | str): Diretório de saída.
            force (bool): Forçar re-download.
            on_done (DONE_CALLBACK | None): Callback por arquivo —
                ``(filename, result)`` com ``result`` em
                ``{"ok", "failed", "skipped"}``.
            dry_run (bool): Planejar sem executar downloads; retorna
                imediatamente ``(0, 0, skipped)``.

        Returns:
            tuple[int, int, int]: (downloads OK, falhas, pares ignorados).

        Raises:
            ValueError: Se algum dataset for desconhecido.
        """
        if dry_run:
            items, skipped = self.plan_sync(datasets, anos, output_dir)
            if on_done is not None:
                for item in items:
                    on_done(item.filename, "skipped")
                if skipped:
                    on_done("pares ignorados fora da cobertura do dataset", "skipped")
            return 0, 0, skipped

        items, skipped = self.plan_sync(datasets, anos, output_dir)
        ok, failed = self.download_items(items, output_dir, force, on_done)
        if skipped and on_done is not None:
            on_done("pares ignorados fora da cobertura do dataset", "skipped")
        return ok, failed, skipped

    def download_items(
        self,
        items: list[SyncPlanItem],
        output_dir: Path | str = DEFAULT_OUTPUT,
        force: bool = False,
        on_done: DONE_CALLBACK | None = None,
    ) -> tuple[int, int]:
        """Baixar itens já planejados, com tolerância a falhas por item.

        Args:
            items: Itens de plano (ex.: vindos de ``plan_sync`` ou de um
                plano de checagem filtrado).
            output_dir: Diretório de saída (recalcula o destino a partir do
                nome canônico do arquivo).
            force: Forçar re-download.
            on_done: Callback por arquivo — ``(filename, result)``.

        Returns:
            tuple[int, int]: (downloads OK, falhas). A causa de cada falha
                fica em ``self.failures`` e no log (WARNING).
        """
        ok = failed = 0
        self.failures = []
        self.contagem = ContagemDeDownloads()
        for item in items:
            ok_one, failed_one = self._download_one(
                item.dataset, item.ano, item.uf, output_dir, force
            )
            ok += ok_one
            failed += failed_one
            if on_done is not None:
                on_done(item.filename, "ok" if ok_one else "failed")
        return ok, failed

    def check_item(self, item: SyncPlanItem) -> dict:
        """Verificar frescor de um item planejado sem baixar.

        Faz HEAD na URL e compara contra o arquivo local usando o mesmo
        predicado de freshness do download.

        Args:
            item: Item de plano de sincronização.

        Returns:
            dict: Veredicto com as chaves de ``CheckPlanItem`` do SDK mais
                ``entry`` (reconstruível para download posterior).
        """
        base = {
            "dataset": item.dataset,
            "id": item.filename,
            "url": item.url,
            "partition": str(item.ano) + (f"-{item.uf}" if item.uf else ""),
            "local_path": str(item.target),
            "entry": {
                "id": item.filename,
                "url": item.url,
                "dataset": item.dataset,
                "ano": item.ano,
                "uf": item.uf,
                "filename": item.filename,
            },
        }
        try:
            head = self.http.head(item.url)
        except Exception as exc:
            return {
                **base,
                "remote_etag": None,
                "remote_last_modified": None,
                "remote_size": None,
                "local_exists": item.target.exists(),
                "action": "download",
                "reason": f"metadata-unavailable: {exc}",
            }
        try:
            size = int(head.headers.get("Content-Length") or 0) or None
        except (TypeError, ValueError):
            size = None
        exists = item.target.exists()
        if exists and not is_remote_more_recent(head, item.target):
            action, reason = "skip-up-to-date", "local-fresh"
        else:
            action = "download"
            reason = "not-present" if not exists else "remote-newer"
        return {
            **base,
            "remote_etag": head.headers.get("ETag"),
            "remote_last_modified": head.headers.get("Last-Modified"),
            "remote_size": size,
            "local_exists": exists,
            "action": action,
            "reason": reason,
        }

    def _download_one(
        self,
        dataset: str,
        ano: int,
        uf: str | None,
        output_dir: Path | str,
        force: bool,
    ) -> tuple[int, int]:
        """Executar um download individual, capturando qualquer exceção.

        A falha é registrada em ``self.failures`` e no log, com o arquivo e a
        causa (classe da exceção e mensagem curta).

        Returns:
            tuple[int, int]: (1, 0) em sucesso; (0, 1) em falha.
        """
        tracker = self.stats.track() if self.stats is not None else None
        try:
            self.download(
                dataset, ano, uf, output_dir=output_dir, force=force, progress=tracker
            )
        except Exception as exc:
            nome = _nome_do_arquivo(dataset, ano, uf)
            causa = _causa(exc)
            logger.warning("Falha ao baixar %s: %s", nome, causa)
            self.failures.append((nome, causa))
            if self.stats is not None:
                self.stats.failed()
            return 0, 1
        if self.stats is not None:
            self.stats.succeeded(tracker)
        return 1, 0


def _causa(exc: BaseException) -> str:
    """Causa de uma falha em uma linha: ``Classe: mensagem curta``."""
    texto = " ".join(str(exc).split())
    if len(texto) > _MAX_CAUSE_CHARS:
        texto = texto[: _MAX_CAUSE_CHARS - 1] + "…"
    nome = type(exc).__name__
    return f"{nome}: {texto}" if texto else nome


def _nome_do_arquivo(dataset: str, ano: int, uf: str | None) -> str:
    """Nome do ZIP de um item; cai num rótulo legível se o dataset é inválido."""
    try:
        return _filename(DATASETS[ALIASES.get(dataset, dataset)], ano, uf)
    except KeyError:
        return f"{dataset}_{ano}" + (f"_{uf}" if uf else "")


def _plan_item(
    client: TseClient,
    spec: DatasetSpec,
    ano: int,
    uf: str | None,
    output_dir: Path,
) -> SyncPlanItem:
    """Montar um SyncPlanItem para o par (dataset, ano, UF).

    Args:
        client (TseClient): Cliente base (para resolver a URL).
        spec (DatasetSpec): Especificação do dataset.
        ano (int): Ano eleitoral.
        uf (str | None): Sigla da UF, se houver.
        output_dir (Path): Diretório de saída.

    Returns:
        SyncPlanItem: Item prontinho para download/preview.
    """
    filename = _filename(spec, ano, uf)
    return SyncPlanItem(
        dataset=spec.key,
        dataset_name=spec.name,
        ano=ano,
        uf=uf,
        filename=filename,
        url=client.get_download_url(spec.key, ano, uf),
        target=output_dir / filename,
    )


def _filename(spec: DatasetSpec, ano: int, uf: str | None) -> str:
    """Montar o nome canônico do arquivo ZIP.

    Args:
        spec (DatasetSpec): Especificação do dataset.
        ano (int): Ano eleitoral.
        uf (str | None): Sigla da UF, se houver.

    Returns:
        str: Nome do arquivo (ex: 'consulta_cand_2022.zip').
    """
    if uf is not None:
        return f"{spec.prefix}_{ano}_{uf}.zip"
    return f"{spec.prefix}_{ano}.zip"


def _validar_ano(spec: DatasetSpec, ano: int) -> None:
    """Validar ano eleitoral para o dataset.

    Args:
        spec (DatasetSpec): Especificação do dataset.
        ano (int): Ano a validar.

    Raises:
        ValueError: Se o ano não for eleitoral ou for anterior ao primeiro
            ano coberto pelo dataset.
    """
    if ano not in ELECTION_YEARS:
        msg = (
            f"Ano eleitoral inválido: {ano}. "
            f"Válidos: {ELECTION_YEARS[0]}–{ELECTION_YEARS[-1]}"
        )
        raise ValueError(msg)
    if ano < spec.first_year:
        msg = f"Dataset {spec.key!r} não cobre o ano {ano} (início {spec.first_year})."
        raise ValueError(msg)


def _validar_uf(uf: str | None) -> None:
    """Validar sigla de UF.

    Args:
        uf (str | None): Sigla a validar; None é aceito.

    Raises:
        ValueError: Se a UF informada não existir.
    """
    if uf is not None and uf not in UFS:
        msg = f"UF inválida ou inexistente: {uf!r}."
        raise ValueError(msg)
