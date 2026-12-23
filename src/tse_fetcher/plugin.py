"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import contextlib
import datetime as dt
from pathlib import Path
from types import SimpleNamespace
from typing import Annotated, Any

import typer
from quantilica.cli.sdk import CheckPlan, CheckPlanItem, FetcherApp
from quantilica.cli.ui import expand_years_cli, get_console, setup_rich_logging
from quantilica.core.exceptions import StorageError
from quantilica.core.files import write_text_atomic
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy
from rich.markup import escape
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)
from rich.table import Table

from .client import SyncPlanItem, TseClient
from .constants import ALIASES, DATASETS, DEFAULT_YEAR_RANGE
from .storage import DataRepository

# Os dois itens abaixo vêm do host, mas não existem em hosts antigos: sem eles o
# plugin continua carregando (cliente HTTP próprio; sem ``--summary-json``).
try:
    from quantilica.cli.sdk import default_client
except ImportError:  # pragma: no cover - host sem o cliente padrão
    default_client = None
try:
    from quantilica.cli.summary import DownloadStats, SummaryRecorder
except ImportError:  # pragma: no cover - host anterior ao módulo de resumo
    DownloadStats = SummaryRecorder = None

_DEFAULT_OUTPUT = Path("/data/tse")
console = get_console()

# Catálogo de grupos no schema do SDK (``FetcherApp.groups_dict``).
GROUPS: dict[str, dict[str, Any]] = {
    spec.key: {"name": spec.name} for spec in DATASETS.values()
}


def _new_client() -> TseClient:
    """Cliente do TSE sobre o cliente HTTP padrão do host.

    O cliente padrão respeita ``QUANTILICA_HTTP_*``, ``QUANTILICA_SSL_VERIFY``
    e o pacote de certificados configurado para o host.
    """
    if default_client is None:  # pragma: no cover - host antigo
        return TseClient()
    return TseClient(http=default_client())


def tse_list_datasets(group: str) -> list[dict[str, Any]]:
    """Hook de catálogo exigido pelo ``FetcherApp``.

    O TSE não publica um catálogo navegável por grupo: a expansão de
    arquivos (anos eleitorais e UFs) é feita pelo ``TseClient`` durante o
    ``sync``/``plan_sync``, então o hook não pré-enumerada entradas.

    Args:
        group (str): Chave canônica do grupo (dataset).

    Returns:
        list[dict[str, Any]]: Lista vazia por contrato.
    """
    return []


def tse_path_builder(
    output_dir: Path,
    entry: dict[str, Any],
    last_modified: dt.date | None = None,
) -> Path:
    """Montar o caminho destino de um arquivo usando DataRepository.

    Args:
        output_dir (Path): Diretório de saída.
        entry (dict[str, Any]): Entrada de dataset.
        last_modified (dt.date | None): Data de modificação, se informada.

    Returns:
        Path: Caminho destino estruturado sob {output_dir}/{group}/...
    """
    return DataRepository(output_dir).path_for_entry(entry, last_modified=last_modified)


fetcher = FetcherApp(
    name="tse-fetcher",
    help="Dados eleitorais do TSE (Tribunal Superior Eleitoral).",
    info=FetcherInfo(
        id="tse",
        nome="TSE - Dados Abertos Eleitorais",
        orgao="Tribunal Superior Eleitoral (TSE)",
        licenca="Creative Commons Atribuição (CC BY)",
        homepage="https://dadosabertos.tse.jus.br",
        cadencia="irregular",
        dominio="judiciario",
    ),
    groups_dict=GROUPS,
    aliases_dict={},
    list_datasets=tse_list_datasets,
    path_builder=tse_path_builder,
    default_output=_DEFAULT_OUTPUT,
    build_default_commands=False,  # list/sync próprios (anos eleitorais e UF).
    freshness_policy=FreshnessPolicy.HEAD_OR_MANIFEST,
)

app = fetcher.app


def cmd_list() -> None:
    """Listar datasets disponíveis no ODSele."""
    setup_rich_logging(False, console=console)

    table = Table(show_header=True, header_style="bold")
    table.add_column("Dataset", style="cyan")
    table.add_column("Descrição", style="green")
    table.add_column("1º ano", justify="right")
    table.add_column("Por UF", justify="right")

    for spec in sorted(DATASETS.values(), key=lambda s: s.key):
        table.add_row(
            spec.key,
            spec.name,
            str(spec.first_year),
            "sim" if spec.per_uf else "não",
        )
    console.print(table)
    console.print(f"[bold]Total:[/bold] {len(DATASETS)} datasets disponíveis.")
    if ALIASES:
        legados = ", ".join(sorted(ALIASES))
        alvo = sorted(set(ALIASES.values()))
        console.print(
            f"[dim]Nomes legados (aceitos, mas descontinuados): "
            f"{legados} → {'/'.join(alvo)}[/dim]"
        )


# Mesmo contrato do ``sync`` do ``FetcherApp`` (quantilica-cli >= 0.19.0,
# ``EXIT_SYNC_PARTIAL``): 3 = parte dos arquivos baixou e parte falhou; 1 = nada
# baixou; 0 = sem falhas. Definido aqui para não exigir a versão nova do host.
EXIT_SYNC_PARTIAL = 3


def sync_exit_code(ok: int, failed: int) -> int:
    """Código de saída do ``sync`` dados os itens baixados e os que falharam."""
    if not failed:
        return 0
    return EXIT_SYNC_PARTIAL if ok > 0 else 1


_DatasetsArg = Annotated[
    list[str] | None,
    typer.Argument(help="Datasets a sincronizar. Omitir para baixar todos."),
]
_YearsOpt = Annotated[
    list[str] | None,
    typer.Option(
        "-y",
        "--years",
        help="Anos (ex: 2022) ou intervalos (2020:2022).",
    ),
]
_OutputOpt = Annotated[
    Path,
    typer.Option("-o", "--output", help="Diretório de saída"),
]
_ForceOpt = Annotated[
    bool,
    typer.Option(
        "--force",
        help="Ignora a checagem de frescor local (arquivo/sidecar) "
        "e baixa todas as entradas selecionadas (útil com --from-plan)",
    ),
]
_FromPlanOpt = Annotated[
    Path | None,
    typer.Option(
        "--from-plan",
        help="Baixar somente as entradas com ação 'download' de um plano "
        "gerado por 'check' (ignora datasets/anos).",
    ),
]
_VerboseOpt = Annotated[bool, typer.Option("--verbose", help="Logs detalhados")]
_DryRunOpt = Annotated[
    bool,
    typer.Option("--dry-run", help="Listar arquivos a baixar sem executar download."),
]
_SummaryJsonOpt = Annotated[
    Path | None,
    typer.Option(
        "--summary-json",
        help="Grava ao final um resumo JSON da coleta (total, baixados, "
        "falhas e a causa de cada uma), no formato do 'sync' do host.",
    ),
]


def _sync(
    summary_json: Path | None,
    *,
    datasets: list[str] | None,
    years: list[str] | None,
    output: Path,
    force: bool,
    from_plan: Path | None,
    verbose: bool,
    dry_run: bool,
) -> None:
    """Corpo comum do ``sync`` (com ou sem o módulo de resumo do host)."""
    setup_rich_logging(verbose, console=console)
    if SummaryRecorder is None or DownloadStats is None:
        stats = None
        contexto: Any = contextlib.nullcontext(SimpleNamespace())
    else:
        stats = DownloadStats()
        contexto = SummaryRecorder(
            summary_json,
            fetcher=fetcher.name,
            command="sync",
            stats_source=lambda: stats,
        )
    with contexto as recorder:
        _run_sync(
            recorder,
            stats,
            datasets=datasets,
            years=years,
            output=output,
            force=force,
            from_plan=from_plan,
            dry_run=dry_run,
        )


def _cmd_sync_com_resumo(
    datasets: _DatasetsArg = None,
    years: _YearsOpt = None,
    output: _OutputOpt = _DEFAULT_OUTPUT,
    force: _ForceOpt = False,
    from_plan: _FromPlanOpt = None,
    verbose: _VerboseOpt = False,
    dry_run: _DryRunOpt = False,
    summary_json: _SummaryJsonOpt = None,
) -> None:
    """Baixar/atualizar dados do ODSele (tudo por padrão)."""
    _sync(
        summary_json,
        datasets=datasets,
        years=years,
        output=output,
        force=force,
        from_plan=from_plan,
        verbose=verbose,
        dry_run=dry_run,
    )


def _cmd_sync_sem_resumo(
    datasets: _DatasetsArg = None,
    years: _YearsOpt = None,
    output: _OutputOpt = _DEFAULT_OUTPUT,
    force: _ForceOpt = False,
    from_plan: _FromPlanOpt = None,
    verbose: _VerboseOpt = False,
    dry_run: _DryRunOpt = False,
) -> None:
    """Baixar/atualizar dados do ODSele (tudo por padrão)."""
    _sync(
        None,
        datasets=datasets,
        years=years,
        output=output,
        force=force,
        from_plan=from_plan,
        verbose=verbose,
        dry_run=dry_run,
    )


# O host só repassa ``--summary-json`` se a ajuda do ``sync`` o anuncia: num host
# sem o módulo de resumo a opção nem é declarada.
cmd_sync = _cmd_sync_sem_resumo if SummaryRecorder is None else _cmd_sync_com_resumo


def _linha_da_contagem(client: TseClient) -> str:
    """Resumo do que a rodada fez com cada arquivo (baixado, descartado, trocado)."""
    c = client.contagem
    return (
        f"{c.baixados} baixado(s) do CDN: {c.trocados} com conteúdo novo (trocados), "
        f"{c.descartados} com o mesmo conteúdo (descartados, o arquivo local ficou), "
        f"{c.novos} novo(s); {c.em_dia} em dia (sem download)."
    )


def _erros_do_resumo(client: TseClient, failed: int) -> list[tuple[str, str]]:
    """Erros do ``--summary-json``: arquivo e causa de cada falha."""
    erros = list(client.failures)
    erros.extend(
        ("(não identificado)", "falha sem detalhe") for _ in range(failed - len(erros))
    )
    return erros


def _relatar_falhas(client: TseClient, ok: int, failed: int) -> None:
    """Lista, uma por linha, o arquivo e a causa de cada falha."""
    console.print(f"[yellow]⚠[/yellow]  {ok} OK · [red]{failed} falha(s)[/red]")
    for nome, causa in client.failures:
        console.print(f"  [red]✗[/red] {escape(nome)}: {escape(causa)}")


def _run_sync(
    recorder: Any,
    stats: Any,
    *,
    datasets: list[str] | None,
    years: list[str] | None,
    output: Path,
    force: bool,
    from_plan: Path | None,
    dry_run: bool,
) -> None:
    """Corpo do ``sync``: preenche ``recorder`` e sai com o código do contrato."""
    client = _new_client()
    client.stats = stats

    if from_plan is not None:
        try:
            plan = CheckPlan.from_json(from_plan.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            console.print(f"[red]Plano inválido:[/red] {exc}")
            recorder.error = f"Plano inválido: {exc}"
            raise typer.Exit(code=1) from None
        items = []
        for v in plan.items:
            if v.action != "download":
                continue
            e = v.entry
            spec = DATASETS.get(str(e.get("dataset", "")))
            items.append(
                SyncPlanItem(
                    dataset=str(e.get("dataset", "")),
                    dataset_name=spec.name if spec else str(e.get("dataset", "")),
                    ano=int(e.get("ano", 0)),
                    uf=e.get("uf"),
                    filename=str(e.get("filename", "")),
                    url=str(e.get("url", "")),
                    target=output / str(e.get("filename", "")),
                )
            )
        console.print(
            f"[dim]Plano {from_plan}: {len(items)} entrada(s) com ação "
            f"'download' de {len(plan.items)} verificada(s).[/dim]"
        )
        recorder.total = len(items)
        ok, failed = client.download_items(items, output, force=force)
        recorder.total, recorder.succeeded = ok + failed, ok
        recorder.errors = _erros_do_resumo(client, failed)
        if failed:
            _relatar_falhas(client, ok, failed)
        else:
            console.print(f"[green]✓[/green]  [bold]{ok}[/bold] itens baixados.")
        console.print(f"[dim]{_linha_da_contagem(client)}[/dim]")
        if code := sync_exit_code(ok, failed):
            raise typer.Exit(code)
        return

    anos = expand_years_cli(years, default_range=DEFAULT_YEAR_RANGE, console=console)
    selections = datasets if datasets else sorted(DATASETS)

    # Validação antecipada de nomes de dataset (anos são filtrados no sync).
    try:
        for dataset in selections:
            client.get_dataset(dataset)
    except ValueError as exc:
        console.print(f"[red]Erro:[/red] {exc}")
        recorder.error = str(exc)
        raise typer.Exit(code=1) from None

    if dry_run:
        items, skipped = client.plan_sync(selections, anos, output_dir=output)
        recorder.dry_run = True
        recorder.total, recorder.succeeded, recorder.errors = len(items), 0, []
        table = Table(show_header=True, header_style="bold")
        table.add_column("Dataset", style="cyan")
        table.add_column("Ano", justify="right")
        table.add_column("UF", style="magenta")
        table.add_column("Arquivo", style="green")
        table.add_column("URL", style="dim")
        for item in items:
            table.add_row(
                item.dataset,
                str(item.ano),
                item.uf or "—",
                item.filename,
                item.url,
            )
        console.print(table)
        console.print(
            f"\n[bold]Total:[/bold] {len(items)} arquivo(s) planejados para "
            f"download. {skipped} par(es) ignorado(s) fora da cobertura."
        )
        return

    progress = Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
        console=console,
    )
    ok_total = failed_total = 0
    with progress:
        task = progress.add_task("[cyan]Baixando datasets...[/cyan]", total=None)

        def on_done(filename: str, result: str) -> None:
            nonlocal ok_total, failed_total
            if result == "ok":
                ok_total += 1
            elif result != "skipped":
                failed_total += 1
            progress.update(
                task,
                completed=ok_total + failed_total,
                description=(
                    f"[cyan]{filename}[/cyan]  "
                    f"[green]{ok_total}✓[/green] [red]{failed_total}✗[/red]"
                ),
            )

        ok, failed, skipped = client.sync(
            selections,
            anos,
            output_dir=output,
            force=force,
            on_done=on_done,
        )

    recorder.total, recorder.succeeded = ok + failed, ok
    recorder.errors = _erros_do_resumo(client, failed)
    if failed:
        _relatar_falhas(client, ok, failed)
        console.print(f"[dim]{skipped} skip[/dim]")
    else:
        console.print(
            f"[green]✓[/green]  [bold]{ok}[/bold] itens baixados."
            f" [dim]{skipped} skip[/dim]"
        )
    console.print(f"[dim]{_linha_da_contagem(client)}[/dim]")
    if code := sync_exit_code(ok, failed):
        raise typer.Exit(code)


def cmd_check(
    datasets: Annotated[
        list[str] | None,
        typer.Argument(help="Datasets a verificar. Omitir para verificar todos."),
    ] = None,
    years: Annotated[
        list[str] | None,
        typer.Option(
            "-y",
            "--years",
            help="Anos (ex: 2022) ou intervalos (2020:2022).",
        ),
    ] = None,
    output: Annotated[
        Path,
        typer.Option("-o", "--output", help="Diretório de saída"),
    ] = _DEFAULT_OUTPUT,
    as_json: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Imprime o plano em JSON (para 'sync --from-plan').",
        ),
    ] = False,
    out: Annotated[
        Path | None,
        typer.Option(
            "--out",
            help="Grava o plano JSON neste arquivo (atômico) e imprime "
            "só um resumo; prevalece sobre --json",
        ),
    ] = None,
    verbose: Annotated[bool, typer.Option("--verbose", help="Logs detalhados")] = False,
) -> None:
    """Verificar remoto × local sem baixar (plano de freshness)."""
    setup_rich_logging(verbose, console=console)
    anos = expand_years_cli(years, default_range=DEFAULT_YEAR_RANGE, console=console)
    selections = datasets if datasets else sorted(DATASETS)
    client = _new_client()

    try:
        for dataset in selections:
            client.get_dataset(dataset)
    except ValueError as exc:
        console.print(f"[red]Erro:[/red] {exc}")
        raise typer.Exit(code=1) from None

    planned, skipped = client.plan_sync(selections, anos, output_dir=output)
    verdicts = [client.check_item(item) for item in planned]
    generated = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    plan = CheckPlan(
        fetcher="tse-fetcher",
        output_dir=str(output),
        generated_at=generated,
        items=[CheckPlanItem(**v) for v in verdicts],
    )
    if out is not None:
        try:
            write_text_atomic(out, plan.to_json())
        except (OSError, StorageError) as exc:
            console.print(f"[red]Falha ao gravar o plano em {out}: {exc}[/red]")
            raise typer.Exit(code=1) from None
        console.print(f"{plan.summary_line()} Plano gravado em {out}")
    elif as_json:
        console.print(plan.to_json(), markup=False, soft_wrap=True)
    else:
        plan.render_table()
    if skipped:
        console.print(f"[dim]{skipped} par(es) ignorado(s) fora da cobertura.[/dim]")


def cmd_info(
    dataset: Annotated[
        str,
        typer.Argument(help="Nome canônico do dataset (veja 'list')."),
    ],
) -> None:
    """Exibir metadados de um dataset específico."""
    setup_rich_logging(False, console=console)

    client = _new_client()
    try:
        spec = client.get_dataset(dataset)
        url = client.get_download_url(spec.key, spec.first_year)
    except ValueError as exc:
        console.print(f"[red]Erro:[/red] {exc}")
        raise typer.Exit(code=1) from None
    console.print(
        Panel(
            f"[bold cyan]{spec.name}[/bold cyan]\n"
            f"Prefixo: [cyan]{spec.prefix}[/cyan]\n"
            f"Primeiro ano: [cyan]{spec.first_year}[/cyan]\n"
            f"Arquivo por UF: [cyan]{'sim' if spec.per_uf else 'não'}[/cyan]\n"
            f"[dim]{url}[/dim]",
            title=f"Dataset {spec.key}",
        )
    )


fetcher.attach_command(cmd_list, name="list")
fetcher.attach_command(cmd_sync, name="sync")
fetcher.attach_command(cmd_check, name="check")
fetcher.attach_command(cmd_info, name="info")


def convert(
    input_dir: Path,
    lake_dir: Path,
    *,
    dataset: list[str] | None = None,
    force: bool = False,
) -> Any:
    """Converte arquivos brutos do TSE para o lake Hive (Parquet)."""
    try:
        from tse_fetcher import lake
    except ImportError as exc:
        raise ImportError(
            "Conversão para o lake requer o extra 'analysis'. "
            "Instale com: quantilica install tse --extra analysis"
        ) from exc

    return lake.converter.convert(input_dir, lake_dir, datasets=dataset, force=force)


fetcher.command_convert(convert)
fetcher.command_pipeline(convert)
