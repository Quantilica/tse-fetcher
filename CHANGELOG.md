# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [0.7.1] - 2027-01-01

### Alterado

- **O que era cópia local passa a vir do `quantilica-core` e do `quantilica-analytics` (kit do fetcher).** `cli.py` usa `load_host_app`/`standalone_main`; o `convert` do plugin vem de `lazy_lake_convert`; `contrato()` e a mensagem de erro em uma linha usam `load_packaged_contract` e `one_line` do `quantilica-analytics`; o `ConvertResult` local dá lugar ao de `quantilica.analytics.lake`. Os testes de molde (identidade, CLI autônoma, `convert` sem o extra e documentação) viram uma classe de `quantilica.core.testing`; o que é próprio da fonte continua nos testes daqui. Nada muda na saída dos comandos. Os pisos sobem para `quantilica-core>=0.45.0` e `quantilica-analytics>=0.25.0`.

### Adicionado

- Teste do catálogo (`DATASETS`, apelidos e a janela de anos eleitorais), sem rede.

## [0.7.0] - 2026-12-23

### Corrigido

- **O ZIP que o CDN regenera todo dia com o mesmo dado não troca mais o arquivo local.** O TSE regera os ZIPs dos anos recentes toda noite (outra data e hora de geração nas colunas `DT_GERACAO`/`HH_GERACAO`, linhas em outra ordem), com `Last-Modified` novo e bytes diferentes; o `sync` os baixava e substituía o arquivo, e quem versiona o dado bruto pelo sha256 guardava uma versão por dia. Agora o fetcher calcula uma assinatura de conteúdo do ZIP baixado (o cabeçalho e o conjunto das linhas de cada CSV, sem as duas colunas de geração e sem a ordem; para os demais membros, nome, tamanho e CRC-32) e a compara com a do arquivo que já está no disco. Se forem iguais, descarta o baixado e mantém o arquivo anterior intacto (mesmos bytes, mesmo sha256, mesmo manifesto, com `verified_at` atualizado). Se diferirem (retificação, linha incluída ou removida), o baixado substitui o anterior, como antes. A assinatura fica no manifesto, em `content_sha256` e `normalizer` (campos que o esquema já tinha). Uma coluna de geração diferente num arquivo que mudou de fato continua valendo: a data de geração gravada é a da última versão com dado novo.
- O resumo do `sync` informa quantos arquivos foram baixados do CDN, quantos trocaram o arquivo local (conteúdo novo), quantos foram descartados (mesmo conteúdo), quantos eram novos e quantos estavam em dia.

### Adicionado

- **Contrato de colunas por dataset** (`src/tse_fetcher/contratos/<dataset_id>.columns.toml`, empacotado com o fetcher e lido por `tse_fetcher.lake.contrato()`): nomes descritivos, nome na fonte (com os sinônimos de cada era), tipo, formato, marcadores que viram nulo, descrição e unidade de cada coluna dos quatro datasets declarados (`candidatos` 51 colunas, `bens-candidatos` 19, `votacao-munzona` 52 e `prestacao-contas` 102, a união das quatro tabelas). A tabela Variáveis das páginas em `docs/datasets/` passa a derivar dele.

### Alterado

- **BREAKING (para quem lê o lake): o Parquet dos quatro datasets passa a ser tipado e os nomes das colunas mudam** (`contract_version` 2, `quantilica.schema_version` 2). Datas viram `date`, as horas do dia (`hora_geracao` e `hora_ultima_atualizacao_bem`, `HH:MM:SS` na fonte) viram `time` (`time64[us]`), valores em reais viram `decimal(18,2)`, votos, turno, zona, número de urna e de partido viram `int32`, o indicador de voto em trânsito vira lógico, e os prefixos da fonte são escritos por extenso (`cd_` → `codigo_`, `nm_` → `nome_`, `ds_` → `descricao_`, `nr_` → `numero_`, `dt_` → `data_`, `vr_` → `valor_`, `sg_` → `sigla_`, `sq_` → `sequencial_`, `qt_` → `quantidade_`, `tp_` → `tipo_`). Exemplos: `nr_cpf_candidato` → `cpf_candidato`, `sq_candidato` → `sequencial_candidato`, `cd_municipio` → `codigo_municipio_tse` (é o código do TSE, não o do IBGE), `vr_bem_candidato` → `valor_bem`, `qt_votos_nominais` → `quantidade_votos_nominais`, `vr_receita` → `valor_receita`, `aa_eleicao` → `ano_eleicao`, `st_turno` → `numero_ultimo_turno` (na prestação de contas). O mapa completo de nomes, antigo para novo, está em `docs/datasets/<dataset>.md` (tabela Variáveis, colunas *Coluna no lake* e *Na fonte*; as grafias antigas eram as da fonte em minúsculas). **Para quem atualiza:** reconverta o lake com `tse-fetcher convert -i <diretório do bruto> --lake <diretório do lake>`; o contrato novo reconverte os ZIPs sem `--force`, e o Parquet de versões anteriores é reescrito tipado. Quem tem consultas, visões ou tabelas derivadas sobre as colunas antigas precisa migrá-las.
- Os marcadores que o LEIAME do TSE define como campo em branco (`#NULO`, `#NULO#` e `-1` nos numéricos) viram nulo (nome social, federação, CNPJ, nomes, siglas, sequenciais, CPF/CNPJ de doador e fornecedor, CNAE, município, números e descrições livres), em vez de texto literal. Marcadores com significado próprio ficam literais: `-4` e `NÃO DIVULGÁVEL` (dado pessoal não divulgável, inclusive o `-4` de `cpf_candidato`, `cpf_vice_candidato` e `numero_titulo_eleitoral_candidato`) e `#NE`/`-3` (informação não registrada naquele ano); cada descrição de coluna diz o que o literal significa. Nas colunas de código de domínio fechado e na descrição que as acompanha (situação da candidatura, julgamento, cassação, diploma, totalização, gênero, grau de instrução, estado civil, cor/raça, ocupação, fonte/origem/espécie da receita, esfera partidária, tipo de fornecedor e origem da despesa) ficam como a fonte publica, porque são a legenda.
- Na `prestacao-contas` o Parquet de cada tabela (`receitas`, `doador-originario`, `despesas-contratadas`, `despesas-pagas`) traz só as colunas da tabela; as outras (de 42 a 79, conforme a tabela, das 102 do contrato) não são gravadas e ficam listadas em `quantilica.missing_columns` no rodapé. O mesmo vale para uma coluna que o CSV de uma eleição não tem (`cnpj_candidato` em `candidatos` de 2018 e 2020). Quem lê vários arquivos junta pelo nome (`union_by_name` no DuckDB, `scan_dataset` no Polars).
- Na `votacao-munzona` as colunas de diploma que a fonte grafa de um jeito em 2018 (`CD/DS_SITUACAO_DIPLOMA`) e de outro de 2020 em diante (`CD/DS_SITUACAO_DCONST_DIPLOMA`) são uma coluna só por conceito no lake (`codigo_situacao_desconstituicao_diploma` e `descricao_situacao_desconstituicao_diploma`; 50 colunas no contrato, em vez de 52): ocupam a mesma posição do cabeçalho (31 e 32), o LEIAME dá a mesma aplicabilidade (a partir de 2024) e os valores de 2018 são só `-3`/`#NE`, então não há conflito.
- Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar, com o nome da coluna na mensagem; antes ela era gravada como texto. Um valor que não converte vira nulo até 0,1% das linhas do arquivo (quatro datas de nascimento e cinco datas de pagamento com ano de um a três dígitos no lake conferido) e, acima disso, derruba o arquivo.
- A tag de conversão dos ZIPs (`quantilica.converter`) passa a levar o sha256 do contrato, e a checagem de "ZIP em dia" confere a versão do contrato: editar um contrato reconverte os ZIPs sem abrir os que já estão em dia.
- A mensagem de erro de conversão de um arquivo passa a ter todas as linhas do erro do motor (antes, só a primeira), para que a coluna que falhou apareça.
- O extra `analysis` passa a exigir `quantilica-analytics>=0.24.0` (contrato de colunas tipado e omissão das colunas ausentes da fonte) e o fetcher, `quantilica-core>=0.38.0`.
- Os datasets conhecidos e não declarados (`votacao-secao`, `detalhe-votacao-munzona`, `detalhe-votacao-secao`, `eleitorado`, `redes-sociais`, `motivo-cassacao`, `vagas` e `boletim-urna`) não têm contrato e continuam convertidos como texto, se seus arquivos aparecerem no diretório de entrada.

## [0.6.2] - 2026-12-09

### Corrigido

- O conversor do lake roteava `votacao_secao_<ano>_<UF>.zip` solto na raiz para `votacao-munzona`, porque o apelido curto `votacao` casava antes do prefixo `votacao_secao`. Agora vale o prefixo mais longo, e um teste cobre todos os prefixos conhecidos, na raiz e em pasta.

### Alterado

- O conversor passa a declarar só os quatro datasets que o fetcher baixa (`candidatos`, `bens-candidatos`, `prestacao-contas` e `votacao-munzona`). Os outros oito (`votacao-secao`, `detalhe-votacao-munzona`, `detalhe-votacao-secao`, `eleitorado`, `redes-sociais`, `motivo-cassacao`, `vagas`, `boletim-urna`) passam a `catalogado` na documentação: conhecidos e não coletados. O conversor ainda os converte se os arquivos aparecerem no diretório de entrada, e registra um aviso de que o dataset não está declarado.

## [0.6.1] - 2026-12-01

### Alterado

- **Conversão para o lake mais rápida.** O build abre uma única conexão DuckDB por dataset (`LakeWriter.session()` do `quantilica-analytics` 0.16.0), em vez de uma por arquivo ou por membro de ZIP. Os arquivos são processados dataset a dataset (dentro de cada um, na ordem de caminho de antes) e a conexão fecha quando o dataset muda. O resultado no lake é o mesmo; a economia é de 10 a 35 ms por gravação. O piso de `quantilica-analytics` sobe para 0.16.0.

## [0.6.0] - 2026-11-28

### Adicionado

- `sync --summary-json ARQUIVO`: grava o resumo da coleta no formato do `sync` do `quantilica-cli` (`schema_version` 1: `total`, `succeeded`, `failed`, `downloaded`, `skipped`, `bytes_downloaded` e `errors` com o arquivo e a causa de cada falha). A opção aparece na ajuda do `sync`, então o host a repassa. Num host sem o módulo `quantilica.cli.summary` o plugin continua carregando, e a opção não é declarada.

### Alterado

- O `sync`, o `check` e o `info` usam o cliente HTTP padrão do host (`default_client()`), que respeita `QUANTILICA_HTTP_*`, `QUANTILICA_SSL_VERIFY` e o pacote de certificados, em vez de um `HttpClient` próprio. `TseClient` aceita um `http=` pronto; sem ele (uso como biblioteca) segue criando o seu.
- `DEFAULT_YEAR_RANGE` deixa de ser o literal `2018:2026`: vai de 2018 ao último ano eleitoral cujos ZIPs já devem existir (nova função `default_year_range`). O ano par corrente só entra a partir de 15 de agosto (`CURRENT_ELECTION_YEAR_FROM`); antes disso a janela termina na eleição anterior, para que de janeiro a agosto de um ano eleitoral os 404 de arquivos ainda não publicados não deixem o `sync` com saída 3 todo dia. Com `-y` explícito qualquer ano eleitoral pode ser pedido.
- Os testes exigem `quantilica-cli>=0.27.0` (módulo `quantilica.cli.summary`).

### Corrigido

- `download`: o conteúdo recebido é conferido como ZIP pela assinatura (`expected_format="zip"`) antes de ser gravado. Isso recusa o que não é um ZIP válido (cabeçalho errado, arquivo truncado sem o diretório central), além do que o cliente já recusava (página HTML ou bloqueio com status 200). O arquivo recusado conta como falha do `sync` (saída `3` ou `1`) e, como o cliente grava num temporário e só substitui o destino depois da validação, o arquivo bom que já estava lá permanece intacto; testes cobrem os três casos com o cliente HTTP real.
- `sync`: a causa de cada falha deixou de ser engolida. Cada arquivo que falha gera uma linha em WARNING com o nome e a causa (classe da exceção e mensagem curta), e o fim do comando lista os que falharam. `TseClient.failures` guarda os pares `(arquivo, causa)` da última rodada.

## [0.5.1] - 2026-11-19

### Adicionado

- Testes: identidade do registro conferida.

### Alterado

- CI e infraestrutura alinhados ao template (fetcher-template v0.2.1).

### Corrigido

- `lake`: o build sem mudança não lê mais o ZIP do bruto. Antes de abrir e extrair o ZIP, localiza no lake os Parquets gravados a partir dele (pelo rodapé) e, estando todos em dia, só conta `skipped`, sem contar linhas do `BRASIL` nem ler membro algum. O CSV avulso já pulava antes da leitura. Mesma contagem de `converted`/`skipped`/`errors`; `force` e bruto novo seguem convertendo.
- `lake`: um ZIP só é dado por completo (pulo sem abri-lo) quando todas as suas saídas, declaradas ao lake antes da primeira gravação (`origin_outputs`: uma por membro, a partição e a chave do membro), existem com o sha256 atual (`LakeWriter.origin_complete`). Uma conversão interrompida ou um membro que falhou deixa de virar pulo permanente: o ZIP é reaberto e só o que falta é gravado. Membro com erro de nome (sem ano, tabela da prestação de contas não reconhecida) entra na declaração como saída que nunca existe, então o erro volta a ser reportado a cada build, como antes. A busca por `rglob` que mascarava mudança de partição foi removida. Lake gravado sem a declaração reconverte uma vez. `skipped` de um ZIP em dia conta as saídas. Exige `quantilica-analytics>=0.15.0`.
- `lake`: mudança no código que deriva chaves, partições ou o filtro de membros dos ZIPs passa a ser detectada pelo pulo. A constante `LAKE_LAYOUT_REVISION` (começa em 1; incremente SÓ quando mudar como chaves, partições ou o filtro de membros são derivados) é gravada no rodapé dos Parquets de ZIP (`quantilica.converter`, agora `tse-fetcher layout-<revisão>` em vez da versão do pacote) e conferida antes do pulo: com outra revisão no lake o ZIP é reaberto e regravado; a versão do pacote não reconverte. A reconversão não apaga as saídas de chaves antigas. Lake gravado com a tag anterior reconverte os ZIPs uma vez.
- CI: o pyproject declara o PyPI antes do índice Quantilica (`[[tool.uv.index]]`), e o workflow perde `--index` e `--index-strategy`. Com a estratégia padrão `first-index`, o `uv sync` só consulta o índice para o que não está no PyPI (`quantilica-analytics`) e deixa de receber o 503 intermitente que o GitHub Pages devolve a caminhos inexistentes.

## [0.5.0] - 2026-11-11

### Adicionado
- O fetcher declara os fatos da fonte (`FetcherInfo`: id canônico, apelidos, órgão, licença, página e cadência) para o registro de fetchers da Quantilica.

### Alterado
- Requer `quantilica-core>=0.19.0` (e `quantilica-cli>=0.17.0` como host).

### Corrigido
- `sync` (com ou sem `--from-plan`) não sai mais com código 0 quando algum arquivo falha: sai com `3` se parte dos arquivos baixou e parte falhou, com `1` se nada baixou e com `0` sem falhas, o mesmo contrato do `sync` dos demais fetchers.

## [0.4.0] - 2026-11-10

### Adicionado
- `docs/`: documentação dos dados conforme a norma, com uma página por dataset (12) e o esquema de referência dos quatro que o fetcher baixa e converte (`candidatos`, `bens-candidatos`, `votacao-munzona` e `prestacao-contas`). Os oito restantes ficam como `so-bruto`: o conversor os reconhece, mas o fetcher não os baixa. `tests/test_docs.py` verifica a pasta.

### Corrigido
- `lake`: `candidatos`, `bens-candidatos`, `votacao-munzona` e `prestacao-contas` não contam mais as linhas em dobro. O ZIP traz um CSV por UF, o `BR` (registros de âmbito nacional, como a eleição presidencial) e o `BRASIL` (consolidado que repete as UFs e o `BR`), e o conversor lia todos. Agora o `BRASIL` só é lido quando o ZIP não tem arquivos por UF (na prestação de contas a decisão é por família de arquivos); quando é descartado, o conversor confere o número de linhas dele com a soma das UFs e do `BR` e, se divergir, registra um aviso com as três contagens (o lake fica com as UFs e o `BR`). O descartado não conta em `skipped`. O `BR` vai para a partição `uf=br`, também em CSV avulso (antes ia, com o `BRASIL`, para `uf=__HIVE_DEFAULT_PARTITION__`). Nos arquivos conferidos de 2018, `candidatos` passa de 58.574 para 29.287 linhas e `bens-candidatos` de 187.054 para 93.527 (as UFs mais o `BR`). Os demais datasets não mudam.
- `lake`: o ZIP de redes sociais, publicado pela fonte como `rede_social_candidato_<ano>.zip`, passa a ser reconhecido como `redes-sociais` (o nome antigo `redes_sociais_candidatos` continua valendo). O mesmo vale para a pasta de destino do bruto.

**Como reconverter.** O `BRASIL` deixa de ser lido e o `BR` muda de partição, e o conversor só remove Parquets com a mesma chave de arquivo; uma reconversão, mesmo com `--force`, deixaria os Parquets antigos e as linhas continuariam em dobro. Antes de reconverter, apague do lake as pastas dos datasets afetados:

- `tse/candidatos/`
- `tse/bens-candidatos/`
- `tse/votacao-munzona/`
- `tse/prestacao-contas/`

Depois converta de novo esses datasets. Os outros datasets (`votacao-secao`, `detalhe-votacao-munzona`, `detalhe-votacao-secao`, `eleitorado`, `motivo-cassacao`, `vagas`, `boletim-urna`) não precisam ser refeitos.

### Alterado
- **Mudança incompatível em `prestacao-contas`:** o dataset ganha a partição `tabela`, e as chaves de partição passam de `[ano, uf]` para `[ano, tabela, uf]` (`ano=2026/tabela=receitas/uf=ac/`). O id do dataset não muda. As quatro tabelas do ZIP, que tinham colunas diferentes e se misturavam num esquema de 102 colunas, agora ficam em partições próprias, derivadas do prefixo do nome do membro: `receitas_candidatos` (`receitas`), `receitas_candidatos_doador_originario` (`doador-originario`), `despesas_contratadas_candidatos` (`despesas-contratadas`) e `despesas_pagas_candidatos` (`despesas-pagas`). Cada partição tem só as suas colunas (60, 23, 53 e 28). Membro com prefixo desconhecido não é convertido e aparece nos erros do resultado. O esquema de referência continua sendo a união das colunas (102). Quem lia o dataset deve passar a filtrar por `tabela`.

**Como reconverter `prestacao-contas`.** Apague a pasta `tse/prestacao-contas/` do lake (a mesma que a correção da dupla contagem já pedia apagar) e converta o dataset de novo; as pastas antigas `ano=<ano>/uf=<uf>/` não são removidas por uma reconversão.

## [0.3.3] - 2026-11-07

### Corrigido
- `lake`: campos entre aspas com quebra de linha dentro (descrição de bem do candidato, textos da prestação de contas) encerravam o registro no meio e a conversão falhava com `CSV Error on Line`. Agora o CSV é lido com aspas duplas como delimitador e escape, e a quebra fica preservada no valor. A leitura desses arquivos passa a usar uma thread só.

## [0.3.2] - 2026-11-06

### Corrigido
- Anos eleitorais deixam de ser uma lista fixa até 2026: são calculados a partir da data (o ano par seguinte, como 2028, entra quando chegar), sem mudar os ids atuais.
- `lake`: arquivos de documentação dentro dos ZIPs (`LEIAME*`, `readme*`) não são lidos como dados.

## [0.3.1] - 2026-11-04

### Corrigido
- Sem o extra `analysis`, o comando `convert` termina com código 1 e a instrução de instalação (`quantilica install tse --extra analysis`), sem traceback.

### Alterado
- O diretório de saída padrão (`/data/tse`) passa a ser declarado explicitamente no plugin; o valor não muda.

## [0.3.0] - 2026-11-04

### Corrigido
- Política de frescor volta a F1 (`HEAD_OR_MANIFEST`): `REMOTE_ONLY` (F3, para fontes sem validadores) causava re-download diário de fontes com Last-Modified/ETag, porque descartava o Last-Modified e o nome do arquivo caía em `@hoje`.

### Alterado
- Exige `quantilica-core>=0.16.0`.

## [0.2.0] - 2026-10-20

### Adicionado
- Comandos `quantilica tse check --out <path>` e `sync --from-plan` para plano de download determinístico e integração com pipelines de carga.
- Suporte a `sync --force` para forçar download mesmo quando arquivos locais existem.

### Alterado
- `cli.py` protege o import do plugin; sem o host a CLI standalone sai com código 1 e orienta `quantilica install tse`.
- Datasets `receitas` e `despesas` substituídos por `prestacao_contas` (arquivo nacional consolidado de receitas e despesas de candidatos): o TSE removeu do CDN os arquivos particionados por UF (ex: `despesas_candidato_2020_RJ.zip` → HTTP 404, centenas de falhas em execuções agendadas diárias). Nomes legados continuam aceitos como aliases no `.get_dataset`/`plan_sync`/`sync`/`download`, deduplicados para um único download nacional.
- `DatasetSpec` ganha campo `path` (diretório remoto no CDN independente do prefixo do arquivo) para acomodar o novo layout `prestacao_contas`.

### Corrigido
- Sync completo (`quantilica tse sync`) não gera mais 404 em massa: todas as 19 URLs do plano padrão 2018–2026 verificadas como HTTP 200 no CDN.

## [0.1.0] - 2026-10-05

### Adicionado
- Versão inicial do coletor de dados eleitorais do TSE (Tribunal Superior Eleitoral).
- `constants.py`: URL base do CDN ODSele, 5 datasets (`candidatos`, `bens`, `votacao`, `receitas`, `despesas`), anos eleitorais 1994–2026 e siglas de UF.
- `client.py`: `TseClient` com `list_datasets()`, `get_download_url()`, `download()` (gravação atômica + manifest SHA-256 via `quantilica-core`), `sync()` bulk tolerante a falhas e `plan_sync()` com dataclass `SyncPlanItem`.
- Flag `--dry-run` no comando `sync` (CLI nativa e plugin Typer/Rich com pré-visualização em tabela Rich).
- Integração ao ecossistema via `FetcherApp` (`quantilica.cli.sdk`) com thin wrapper em `cli.py` e entry points `tse-fetcher` e `quantilica tse`.
