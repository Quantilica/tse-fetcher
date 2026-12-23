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

## Lake em Parquet tipado

Os quatro datasets que o conversor declara (`candidatos`, `bens-candidatos`, `votacao-munzona` e `prestacao-contas`) vão para o lake como Parquet **tipado**, com nomes descritivos em português no lugar dos prefixos da fonte (`NR_CPF_CANDIDATO` → `cpf_candidato`; `CD_MUNICIPIO` → `codigo_municipio_tse`; `VR_BEM_CANDIDATO` → `valor_bem`; `QT_VOTOS_NOMINAIS` → `quantidade_votos_nominais`). Datas `DD/MM/AAAA` viram `date`, as horas do dia (`hora_geracao` e `hora_ultima_atualizacao_bem`, `HH:MM:SS` na fonte) viram `time` (`time64[us]`), valores em reais viram `decimal(18,2)`, votos, turno, zona, número de urna e de partido viram `int32` e o indicador `S`/`N` de voto em trânsito vira lógico. Códigos, CPF, CNPJ, título de eleitor e sequenciais continuam texto, sem máscara e com os zeros à esquerda. Só o que o LEIAME do TSE define como campo em branco (`#NULO`, `#NULO#`, `-1` nos numéricos) vira nulo, e só onde não é legenda de um código. O que tem significado próprio fica literal: `-4` e `NÃO DIVULGÁVEL` (dado pessoal não divulgável, inclusive o `-4` do CPF e do título de eleitor) e `#NE`/`-3` (informação não registrada naquele ano).

#### Contrato de colunas

Cada dataset tem um contrato de colunas, um arquivo `contratos/<dataset_id>.columns.toml` empacotado com o fetcher. Ele é a fonte única de nomes e tipos: diz o nome da coluna no lake, o nome (ou nomes, por era) na fonte, o tipo, o formato da data, as sentinelas que viram nulo e a descrição e a unidade que alimentam a documentação. O conversor o lê por `tse_fetcher.lake.contrato(dataset_id)` e o aplica na escrita do Parquet; o rodapé do arquivo registra `quantilica.schema_version`, `quantilica.contract.version` e a contagem de valores que viraram nulo por falha de conversão (`quantilica.cast_nulls`).

- O TSE muda o layout entre eleições (em 2022 entra `NR_CNPJ_CANDIDATO`; em 2020 as colunas de diploma da votação mudam de nome, e o contrato junta as duas grafias numa coluna só). O contrato declara todas as colunas de todas as eras; a coluna que o arquivo não tem não é gravada no Parquet e é listada em `quantilica.missing_columns` (quem lê vários arquivos junta pelo nome, com `union_by_name` no DuckDB ou `scan_dataset` no Polars). Uma coluna do CSV que o contrato **não declara faz a conversão do arquivo falhar**, com o nome da coluna na mensagem: declare-a no contrato (e suba `contract_version`) antes de reconverter.
- A `prestacao-contas` reúne quatro tabelas de colunas diferentes (partição `tabela`); o contrato é a união das 102 colunas, e o Parquet de cada tabela traz só as colunas dela; as das outras três tabelas ficam em `quantilica.missing_columns`.
- Um valor que não converte para o tipo derruba o arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e é contado no rodapé (a fonte tem poucas datas com ano de um a três dígitos).
- Mudar o contrato (versão ou conteúdo) faz o próximo `convert` reconverter os arquivos, sem `--force`; um lake em texto de versões anteriores é reescrito tipado no primeiro `convert`.
- Os datasets conhecidos e não declarados (`votacao-secao`, `eleitorado` e outros) não têm contrato e continuam em texto, se seus arquivos aparecerem no diretório de entrada.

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
