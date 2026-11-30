# tse-fetcher

Coletor de dados eleitorais do **TSE** (Tribunal Superior Eleitoral) — datasets
do CDN de estatísticas eleitorais ([ODSele](https://cdn.tse.jus.br/estatistica/sead/odsele/)):
candidatos, bens, votação por município/zona e prestação de contas (receitas e
despesas).

Parte do ecossistema [Quantilica](https://github.com/Quantilica).

## Instalação

**Requisitos:** Python >= 3.12.

Via hub Quantilica (recomendado — distribuído pelo índice estático PEP 503):

```bash
quantilica install tse

# Com suporte à conversão para o Hive Parquet Lake (extra analysis):
quantilica install tse --extra analysis
```

Para contribuir no repositório (ambiente de desenvolvimento local):

```bash
uv sync
```

O pacote também roda standalone — traz apenas `quantilica-core`
(sem `typer` e `rich`, que vêm com `quantilica-cli`):

```bash
uv add tse-fetcher --index https://index.quantilica.com/simple/

# Com suporte à conversão para o Hive Parquet Lake (extra analysis):
uv add 'tse-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

## Datasets suportados

| Chave | Conteúdo | Prefixo do arquivo | Primeiro ano | Por UF |
|---|---|---|---|---|
| `candidatos` | Candidaturas (consulta_cand) | `consulta_cand` | 1994 | não |
| `bens` | Bens declarados por candidato | `bem_candidato` | 2006 | não |
| `votacao` | Votação nominal por município/zona | `votacao_candidato_munzona` | 1996 | não |
| `prestacao_contas` | Receitas e despesas de campanha (prestação de contas) | `prestacao_de_contas_eleitorais_candidatos` | 2020 | não |

Todos os datasets usam um arquivo nacional único por ano. Desde 2020 o TSE
unificou receitas e despesas de candidatos no portal "Prestação de Contas
Eleitorais"; os antigos arquivos particionados por UF (`receitas_candidato`,
`despesas_candidato`) foram **removidos do CDN** (404). Os nomes legados
`receitas` e `despesas` continuam aceitos como aliases de `prestacao_contas`
(mas não aparecem no catálogo nem no sync completo). Use `--dry-run` para
pré-visualizar o volume antes de baixar.

## Uso como biblioteca

```python
from tse_fetcher import TseClient

client = TseClient()

# Metadados de um dataset
print(client.get_download_url("candidatos", 2022))
# https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_2022.zip

# Download com validação de frescor, gravação atômica e manifest SHA-256
path = client.download("candidatos", 2022, output_dir="/data/tse")

# Prestação de contas consolidada (receitas e despesas, arquivo nacional;
# aliases legados 'receitas' e 'despesas' também são aceitos)
path = client.download("prestacao_contas", 2022, output_dir="/data/tse")

# Pré-visualizar um plano de sync sem tocar na rede
items, skipped = client.plan_sync(["prestacao_contas"], [2022])
print(len(items), skipped)  # 1 arquivo nacional, 0 pares ignorados
```

## CLI

O pacote expõe uma CLI unificada (Typer + Rich via `FetcherApp` de
`quantilica.cli.sdk`), usada tanto pelo entry point `tse-fetcher` quanto pelo
plugin do hub (`quantilica tse`), além do entry point `quantilica.lake`
(`tse_fetcher.lake:converter`) quando instalado com o extra `analysis`:

```bash
tse-fetcher list
tse-fetcher info candidatos
tse-fetcher check -y 2022 --out plano.json
tse-fetcher sync -o /data/tse -y 2018:2026 --verbose
tse-fetcher sync bens votacao -y 2022

# Pré-visualizar o que seria baixado, sem tocar na rede (tabela Rich):
tse-fetcher sync --dry-run
tse-fetcher sync prestacao_contas -y 2022:2026 --dry-run

# Converter arquivos brutos para o Hive Parquet Lake (requer extra analysis):
tse-fetcher convert -i /data/tse --lake /data/lake
tse-fetcher convert -i /data/tse --lake /data/lake --dataset candidatos --force

# Ou executar download + conversão para o lake em sequência:
tse-fetcher pipeline -o /data/tse --lake /data/lake
```

Os comandos `list` (datasets suportados pelo coletor), `info` (metadados de um
dataset), `check` (compara disco e remoto sem baixar, com `--years`/`-y`,
`-o`/`--output`, `--json` e `--out`), `sync` (download, idempotente e tudo por
padrão), `convert` (`-i`/`--input`, `--lake`/`-o`, `--dataset`, `--force`) e
`pipeline` (`-o`/`--output`, `--lake`, `--workers`, `--dry-run`, `--summary-json`)
seguem o vocabulário canônico de fetchers do ecossistema.

Sem `--years`, o `sync` e o `check` cobrem de 2018 até o último ano eleitoral
cujos arquivos já devem existir: o ano eleitoral corrente só entra a partir de 15
de agosto (antes disso os ZIPs do ano ainda não foram publicados). Com `-y` o ano
pode ser pedido a qualquer momento.

### Código de saída e resumo

O `sync` sai com `0` quando todos os arquivos foram baixados (ou já estavam em
dia), `3` quando parte baixou e parte falhou e `1` quando nada baixou. Cada falha
é registrada em log (WARNING) com o arquivo e a causa (classe da exceção e
mensagem curta) e listada ao final do comando. O conteúdo recebido é conferido
como ZIP antes de ser gravado: uma página HTML com status 200, um bloqueio ou uma
resposta truncada contam como falha e não substituem o arquivo que já estava no
destino.

`--summary-json ARQUIVO` grava, ao terminar, o resumo da coleta (`schema_version`
1, `total`, `succeeded`, `failed`, `downloaded`, `skipped`, `bytes_downloaded` e
`errors` com `{id, message}` por arquivo que falhou), no mesmo formato do `sync`
do `quantilica-cli`. A opção exige um host com o módulo `quantilica.cli.summary`
(`quantilica-cli >= 0.27.0`); num host mais antigo o plugin carrega sem ela.

## Proveniência

Todo download garante gravação atômica + um sidecar de manifesto com `sha256`,
URL final, tamanho e timestamps (`quantilica.core.DownloadManifest`, do pacote
`quantilica-core`).

## Histórico de mudanças

Veja [CHANGELOG.md](CHANGELOG.md).

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

MIT — veja [LICENSE](LICENSE).
