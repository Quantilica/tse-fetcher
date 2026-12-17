---
dataset:
  id: "votacao-munzona"
  fonte: "tse"
  titulo: "Votação nominal por município e zona (votacao_candidato_munzona)"
  resumo: "Votos nominais recebidos por cada candidatura em cada município e zona eleitoral, por turno e destinação do voto (válido, anulado, anulado sub judice)."
  orgao: "Tribunal Superior Eleitoral (TSE)"
  pagina_oficial: "https://dadosabertos.tse.jus.br/dataset/resultados-2024"
  licenca: "Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos."
  periodicidade: "diária segundo o portal de dados abertos (extração com data de geração em cada arquivo)"
  cobertura: {inicio: "2018", fim: 2026}
  unidade: "votos de uma candidatura em um município e zona, em um turno e com uma destinação do voto"
  granularidade: {espacial: "zona eleitoral dentro do município, com UF", temporal: "eleição (ano e turno)"}
  formato_bruto: "ZIP por ano com um CSV por UF, mais o consolidado BRASIL (e BR em 2018); CSV em Latin-1 (ISO-8859-1), separador ponto e vírgula, todos os campos entre aspas duplas (inclusive os numéricos), uma linha de cabeçalho"
  lake: {estado: convertido, particoes: ["ano", "uf"], chave: ["ano", "numero_turno", "sequencial_candidato", "codigo_municipio_tse", "numero_zona"], colunas: 50}
  unidades_de_medida: {quantidade_votos_nominais: "votos", quantidade_votos_nominais_validos: "votos"}
  dados_pessoais:
    - {coluna: "nome_candidato", categoria: "nome"}
    - {coluna: "nome_urna_candidato", categoria: "nome"}
    - {coluna: "nome_social_candidato", categoria: "nome social"}
    - {coluna: "sequencial_candidato", categoria: "identificador da pessoa candidata"}
  eras:
    - {desde: "2020", mudanca: "as colunas `CD_SITUACAO_DIPLOMA` e `DS_SITUACAO_DIPLOMA` do arquivo de 2018 passam a se chamar `CD_SITUACAO_DCONST_DIPLOMA` e `DS_SITUACAO_DCONST_DIPLOMA` (mesma posição, 31 e 32); no lake são `codigo_situacao_desconstituicao_diploma` e `descricao_situacao_desconstituicao_diploma`, uma coluna só; o resto do cabeçalho (50 colunas) não muda de 2018 a 2024"}
  revisado_em: 2026-11-10
  versao_fetcher: 0.3.3
---

# Votação nominal por município e zona (votacao_candidato_munzona)

## Resumo

Resultado da votação por candidatura e por zona eleitoral de cada município (arquivo `votacao_candidato_munzona`). Reúne os dados da candidatura (cargo, partido, federação, coligação, situação) e a quantidade de votos nominais por destinação. Serve para somar votos por candidato, partido ou município; é a base mais agregada da apuração por candidato (a votação por seção fica no dataset `votacao-secao`).

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `tse/votacao-munzona` |
| Órgão | Tribunal Superior Eleitoral (TSE) |
| Página oficial | https://dadosabertos.tse.jus.br/dataset/resultados-2024 |
| Licença | Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos. |
| Periodicidade | diária segundo o portal de dados abertos (extração com data de geração em cada arquivo) |
| Cobertura | 2018 a 2026 |
| Unidade (uma linha) | votos de uma candidatura em um município e zona, em um turno e com uma destinação do voto |
| Granularidade | espacial: zona eleitoral dentro do município, com UF; temporal: eleição (ano e turno) |
| Formato bruto | ZIP por ano com um CSV por UF, mais o consolidado BRASIL (e BR em 2018); CSV em Latin-1 (ISO-8859-1), separador ponto e vírgula, todos os campos entre aspas duplas (inclusive os numéricos), uma linha de cabeçalho |
| Estado no lake | convertido |
| Partições | `ano`, `uf` |
| Chave | `ano`, `numero_turno`, `sequencial_candidato`, `codigo_municipio_tse`, `numero_zona` |
| Colunas | 50 |
| Unidades de medida | `quantidade_votos_nominais`: votos; `quantidade_votos_nominais_validos`: votos |
| Dados pessoais | `nome_candidato` (nome); `nome_urna_candidato` (nome); `nome_social_candidato` (nome social); `sequencial_candidato` (identificador da pessoa candidata) |
| Eras | 2020: as colunas `CD_SITUACAO_DIPLOMA` e `DS_SITUACAO_DIPLOMA` do arquivo de 2018 passam a se chamar `CD_SITUACAO_DCONST_DIPLOMA` e `DS_SITUACAO_DCONST_DIPLOMA` (mesma posição, 31 e 32); no lake são `codigo_situacao_desconstituicao_diploma` e `descricao_situacao_desconstituicao_diploma`, uma coluna só; o resto do cabeçalho (50 colunas) não muda de 2018 a 2024 |
| Revisado em | 2026-11-10 |
| Versão do fetcher | 0.3.3 |

## Origem e coleta

- O fetcher baixa `votacao_candidato_munzona_<ano>.zip` do CDN (`https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_candidato_munzona/`). No bruto o nome é o da fonte, com manifesto ao lado.
- Dentro do ZIP: `leiame.pdf` (descartado), um CSV por UF, o consolidado `_BRASIL.csv` e, em 2018, o `_BR.csv` da eleição presidencial.
- Conferido em 2026-11-10 pela listagem do bruto: ZIPs de 2018, 2020, 2022, 2024 e 2026 (o de 2018 descompacta o `BRASIL` em 4,0 GB). Foram abertos para a conferência os de 2018, 2020 e 2024.
- O fetcher aceita desde 1996; o portal publica os anos anteriores.

## Conteúdo

- Unidade de análise: os votos de uma candidatura em um município e zona, por turno e destinação do voto. A chave `ano`, `numero_turno`, `sequencial_candidato`, `codigo_municipio_tse`, `numero_zona` foi única nas amostras (8.402 linhas, as 3.000 primeiras do arquivo do Acre de 2018, 2020 e 2024); não foi conferida no arquivo inteiro.
- Cobertura conferida (linhas do `BRASIL`): 2018: 8.680.108; 2020: 983.614; 2024: 717.288. Os anos 2022 e 2026 estão no bruto e não foram abertos.
- Eras: de 2018 para 2020 mudam os nomes das colunas de situação do diploma (veja a tabela); o lake as une em uma coluna por conceito, porque ocupam a mesma posição do cabeçalho, têm a mesma aplicabilidade no LEIAME (a partir de 2024) e o arquivo de 2018 só traz `-3`/`#NE` nelas; em 2018 as colunas de julgamento, cassação e diploma já existem no cabeçalho, mas a amostra as traz com `#NE`/`-3`.
- Nulos e chave: só amostra (3 × 3.000 linhas do Acre). Nenhuma coluna nula dentro de cada ano. No lake do texto anterior (26.489.950 linhas, conferido em 2026-12-17), `#NULO` e `#NULO#` (nome social e federação) e `-1` (número da federação) viram nulo no lake tipado: 26,4 milhões de linhas ficam sem nome social e 22,9 milhões sem número de federação.

## Variáveis

Descrições do LEIAME oficial do TSE (votacao_candidato_munzona, versão de 2024); onde o texto não define a variável, a célula diz "não informado pela fonte". As colunas são tipadas (data, inteiro, lógico, texto); a coluna Tipo é a do lake.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao` | `DT_GERACAO` | data | Data em que o TSE extraiu os dados para gerar o arquivo. Muda a cada regeração do arquivo, mesmo sem mudança nos dados; não é data de referência. | — | 2018 a 2026 |
| `hora_geracao` | `HH_GERACAO` | texto | Hora da extração (HH:MM:SS, horário de Brasília), que acompanha data_geracao. Fica texto porque o contrato não tem tipo só de hora. | — | 2018 a 2026 |
| `ano_eleicao` | `ANO_ELEICAO` | inteiro | Ano de referência da eleição (quatro dígitos). | ano | 2018 a 2026 |
| `codigo_tipo_eleicao` | `CD_TIPO_ELEICAO` | texto | Código do tipo de eleição: 1 (suplementar), 2 (ordinária) ou 3 (consulta popular). | — | 2018 a 2026 |
| `nome_tipo_eleicao` | `NM_TIPO_ELEICAO` | texto | Nome do tipo de eleição, como a fonte publica (a grafia varia entre arquivos). | — | 2018 a 2026 |
| `numero_turno` | `NR_TURNO` | inteiro | Número do turno da eleição (1 ou 2). | — | 2018 a 2026 |
| `codigo_eleicao` | `CD_ELEICAO` | texto | Código único da eleição no âmbito da Justiça Eleitoral (uma eleição ordinária ou suplementar de um ano). | — | 2018 a 2026 |
| `descricao_eleicao` | `DS_ELEICAO` | texto | Descrição da eleição, como a fonte publica (por exemplo, Eleições Municipais 2024; a caixa varia entre arquivos). | — | 2018 a 2026 |
| `data_eleicao` | `DT_ELEICAO` | data | Data em que a eleição ocorreu. | — | 2018 a 2026 |
| `tipo_abrangencia` | `TP_ABRANGENCIA` | texto | Abrangência territorial da eleição, em uma letra nesta tabela: M (municipal), E (estadual) ou F (federal); nos candidatos a mesma informação vem por extenso. | — | 2018 a 2026 |
| `sigla_uf` | `SG_UF` | texto | Sigla da unidade da federação da candidatura ou da eleição (duas letras). Vale também BR (âmbito nacional), VT (voto em trânsito) e ZZ (exterior), segundo o LEIAME. | — | 2018 a 2026 |
| `sigla_unidade_eleitoral` | `SG_UE` | texto | Sigla da unidade eleitoral da candidatura: a sigla da UF (eleição estadual), BR (nacional) ou o código TSE do município (eleição municipal, até cinco dígitos). | — | 2018 a 2026 |
| `nome_unidade_eleitoral` | `NM_UE` | texto | Nome da unidade eleitoral: Brasil (nacional), o nome da UF (estadual) ou o nome do município (municipal). | — | 2018 a 2026 |
| `codigo_municipio_tse` | `CD_MUNICIPIO` | texto | Código do município no TSE (até cinco dígitos). Não é o código do IBGE. | — | 2018 a 2026 |
| `nome_municipio` | `NM_MUNICIPIO` | texto | Nome do município de apuração dos votos. | — | 2018 a 2026 |
| `numero_zona` | `NR_ZONA` | inteiro | Número da zona eleitoral (de 1 a 3 dígitos). | — | 2018 a 2026 |
| `codigo_cargo` | `CD_CARGO` | texto | Código do cargo disputado (por exemplo, 1 presidente, 11 prefeito, 13 vereador). | — | 2018 a 2026 |
| `descricao_cargo` | `DS_CARGO` | texto | Descrição do cargo disputado, como a fonte publica (a caixa varia entre arquivos). | — | 2018 a 2026 |
| `sequencial_candidato` | `SQ_CANDIDATO` | texto | Sequencial da candidatura, gerado pelos sistemas eleitorais para cada eleição (11 ou 12 dígitos). Liga candidatos, bens, votação e prestação de contas dentro do mesmo ano; não é o número de urna. | — | 2018 a 2026 |
| `numero_candidato` | `NR_CANDIDATO` | inteiro | Número da candidatura na urna (de dois a cinco dígitos; os dois primeiros são o número do partido). | — | 2018 a 2026 |
| `nome_candidato` | `NM_CANDIDATO` | texto | Nome completo da pessoa candidata. | — | 2018 a 2026 |
| `nome_urna_candidato` | `NM_URNA_CANDIDATO` | texto | Nome com que a pessoa candidata aparece na urna. | — | 2018 a 2026 |
| `nome_social_candidato` | `NM_SOCIAL_CANDIDATO` | texto | Nome social da pessoa candidata. Os marcadores #NULO e #NULO# (sem nome social) viram nulo; NÃO DIVULGÁVEL fica como a fonte publica. | — | 2018 a 2026 |
| `codigo_situacao_candidatura` | `CD_SITUACAO_CANDIDATURA` | texto | Código da situação do registro de candidatura. Só é preenchido até as eleições de 2022; depois vale -3 (#NE: informação não registrada naquele ano, segundo o LEIAME). Legenda da fonte: -3 e os demais códigos ficam literais. | — | 2018 a 2026 |
| `descricao_situacao_candidatura` | `DS_SITUACAO_CANDIDATURA` | texto | Descrição da situação do registro de candidatura (APTO, INAPTO, CADASTRADO). Só é preenchida até 2022; depois vale #NE (informação não registrada naquele ano, segundo o LEIAME), literal. | — | 2018 a 2026 |
| `codigo_detalhe_situacao_candidatura` | `CD_DETALHE_SITUACAO_CAND` | texto | Código do detalhe da situação do registro de candidatura (por exemplo, 2 deferido, 14 indeferido). Só até as eleições de 2022; depois -3 (literal). | — | 2018 a 2026 |
| `descricao_detalhe_situacao_candidatura` | `DS_DETALHE_SITUACAO_CAND` | texto | Descrição do detalhe da situação do registro (DEFERIDO, INDEFERIDO, RENÚNCIA...). Só até 2022; depois #NE (literal). | — | 2018 a 2026 |
| `codigo_situacao_julgamento` | `CD_SITUACAO_JULGAMENTO` | texto | Código da situação do julgamento do registro de candidatura. Só a partir de 2024; antes -3 (literal). | — | 2018 a 2026 |
| `descricao_situacao_julgamento` | `DS_SITUACAO_JULGAMENTO` | texto | Descrição da situação do julgamento do registro. Só a partir de 2024; antes #NE (literal). | — | 2018 a 2026 |
| `codigo_situacao_cassacao` | `CD_SITUACAO_CASSACAO` | texto | Código da situação da cassação do mandato. Só a partir de 2024; antes -3 (#NE, não registrada naquele ano); -1 (#NULO numérico, em branco na fonte), ambos literais por serem legenda do código. | — | 2018 a 2026 |
| `descricao_situacao_cassacao` | `DS_SITUACAO_CASSACAO` | texto | Descrição da situação da cassação do mandato (CASSADO, CASSADO COM RECURSO, REGULAR, LEVANTADO). #NE (não registrada naquele ano) antes de 2024 e #NULO (em branco na fonte) quando sem situação, literais por fazerem par com o código. | — | 2018 a 2026 |
| `codigo_situacao_desconstituicao_diploma` | `CD_SITUACAO_DCONST_DIPLOMA` / `CD_SITUACAO_DIPLOMA` | texto | Código da situação da candidatura quanto à desconstituição do diploma (aplicável só a partir das eleições de 2024, segundo o LEIAME). A mesma posição do cabeçalho (31ª coluna) se chama CD_SITUACAO_DIPLOMA no arquivo de 2018, publicado antes da renomeação, e CD_SITUACAO_DCONST_DIPLOMA nos demais; no lake é uma coluna só. Legenda da fonte, literal: -1 (#NULO numérico, em branco), -3 (#NE, não registrada naquele ano; é o único valor de 2018, 2020 e 2022) e os códigos de situação. | — | 2018 a 2026 |
| `descricao_situacao_desconstituicao_diploma` | `DS_SITUACAO_DCONST_DIPLOMA` / `DS_SITUACAO_DIPLOMA` | texto | Descrição da situação quanto à desconstituição do diploma (CANCELADO, REGULAR, CANCELADO COM RECURSO; #NE, não registrada naquele ano, e #NULO, em branco, são marcadores da fonte, literais por fazerem par com o código). No arquivo de 2018 o cabeçalho é DS_SITUACAO_DIPLOMA, a mesma posição (32ª coluna). | — | 2018 a 2026 |
| `tipo_agremiacao` | `TP_AGREMIACAO` | texto | Forma de disputa da candidatura: PARTIDO ISOLADO, COLIGAÇÃO ou FEDERAÇÃO. | — | 2018 a 2026 |
| `numero_partido` | `NR_PARTIDO` | inteiro | Número eleitoral do partido (dois dígitos, por exemplo 13 ou 22). | — | 2018 a 2026 |
| `sigla_partido` | `SG_PARTIDO` | texto | Sigla do partido, como a fonte publica (até 13 caracteres). | — | 2018 a 2026 |
| `nome_partido` | `NM_PARTIDO` | texto | Nome do partido, como a fonte publica (a caixa varia entre arquivos). | — | 2018 a 2026 |
| `numero_federacao` | `NR_FEDERACAO` | inteiro | Número da federação partidária pela qual o partido concorre. O marcador -1 (sem federação) vira nulo. | — | 2018 a 2026 |
| `nome_federacao` | `NM_FEDERACAO` | texto | Nome da federação partidária. Os marcadores #NULO e #NULO# (sem federação) viram nulo. | — | 2018 a 2026 |
| `sigla_federacao` | `SG_FEDERACAO` | texto | Sigla da federação partidária, como a fonte publica (a forma varia: PT/PC do B/PV ou 13-PT/65-PC do B/43-PV). Os marcadores #NULO e #NULO# viram nulo. | — | 2018 a 2026 |
| `descricao_composicao_federacao` | `DS_COMPOSICAO_FEDERACAO` | texto | Partidos que compõem a federação, concatenados por barra, como a fonte publica. Os marcadores #NULO e #NULO# viram nulo. | — | 2018 a 2026 |
| `sequencial_coligacao` | `SQ_COLIGACAO` | texto | Sequencial da coligação pela qual o partido concorre (11 ou 12 dígitos), gerado pelos sistemas eleitorais. | — | 2018 a 2026 |
| `nome_coligacao` | `NM_COLIGACAO` | texto | Nome da coligação; PARTIDO ISOLADO e FEDERAÇÃO nas candidaturas que não são de coligação. | — | 2018 a 2026 |
| `descricao_composicao_coligacao` | `DS_COMPOSICAO_COLIGACAO` | texto | Siglas dos partidos da coligação, concatenadas por barra ou vírgula, como a fonte publica. | — | 2018 a 2026 |
| `voto_em_transito` | `ST_VOTO_EM_TRANSITO` | lógico | Verdadeiro quando a quantidade de votos se refere a voto em trânsito (S na fonte). Todas as linhas conferidas trazem N. | — | 2018 a 2026 |
| `quantidade_votos_nominais` | `QT_VOTOS_NOMINAIS` | inteiro | Votos nominais totalizados para a candidatura na zona do município. | votos | 2018 a 2026 |
| `nome_tipo_destinacao_votos` | `NM_TIPO_DESTINACAO_VOTOS` | texto | Destinação dos votos: Válido, Válido (legenda), Anulado ou Anulado sub judice. | — | 2018 a 2026 |
| `quantidade_votos_nominais_validos` | `QT_VOTOS_NOMINAIS_VALIDOS` | inteiro | Votos nominais válidos: igual a quantidade_votos_nominais quando a destinação é Válido e 0 quando é Anulado ou Anulado sub judice. | votos | 2018 a 2026 |
| `codigo_situacao_totalizacao_turno` | `CD_SIT_TOT_TURNO` | texto | Código da situação de totalização da candidatura no turno (por exemplo, 1 eleito, 2 eleito por QP, 3 eleito por média, 4 não eleito, 5 suplente, 6 vai para o 2º turno; -1 é o #NULO numérico da fonte, em branco, mantido literal por fazer par com a descrição). | — | 2018 a 2026 |
| `descricao_situacao_totalizacao_turno` | `DS_SIT_TOT_TURNO` | texto | Descrição da situação de totalização da candidatura no turno (ELEITO, ELEITO POR QP, ELEITO POR MÉDIA, NÃO ELEITO, SUPLENTE, 2º TURNO; #NULO é o campo em branco da fonte, mantido literal por fazer par com o código). | — | 2018 a 2026 |

## No lake

- Dataset `tse/votacao-munzona`, particionado por `ano` e `uf`, um Parquet por CSV de origem.
- `ano` e `uf` vêm do nome do membro; o `BR` vai para `uf=br` e o `BRASIL` só é lido se o ZIP não tiver os arquivos por UF (então vai para `uf=__HIVE_DEFAULT_PARTITION__`).
- O Parquet é tipado (`quantilica.schema_version` 2), guiado por um contrato de colunas (`contratos/votacao-munzona.columns.toml`, empacotado com o fetcher): nomes por extenso (`QT_VOTOS_NOMINAIS` vira `quantidade_votos_nominais`, `CD_MUNICIPIO` vira `codigo_municipio_tse`), datas `DD/MM/AAAA` como `date`, votos, zona, turno, número de urna, partido e federação como `int32`, `ST_VOTO_EM_TRANSITO` (`S`/`N`) como lógico; códigos e sequenciais ficam texto. `codigo_municipio_tse` é o código do TSE, não o do IBGE. Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar, e um valor que não converte vira nulo até 0,1% das linhas (`quantilica.cast_nulls` no rodapé). O `BRASIL` (4 GB descompactado em 2018) não é mais lido quando o ZIP tem as UFs, o que poupa disco temporário e tempo.
- O esquema de referência (`votacao-munzona.schema.json`) tem 50 colunas, o layout atual; as de diploma de 2018 e de 2020 em diante são as mesmas colunas. Vem do Parquet tipado de uma conversão de amostra (o menor arquivo por UF de cada ano), não dos arquivos inteiros; a coluna Período diz em quais anos o arquivo de origem tem a coluna.

## Cuidados de uso

- **Dupla contagem (corrigida; lake gerado até a versão 0.3.3 ainda tem).** O ZIP traz um CSV por UF, o `BR` (registros de âmbito nacional, quando existe) e o `BRASIL` (consolidado que repete as UFs e o `BR`). O conversor atual não lê o `BRASIL` quando o ZIP tem os arquivos por UF: lê as UFs (`uf=<sigla>`) e o `BR` (`uf=br`, com `sigla_uf` = `BR`); se o ZIP só tiver o `BRASIL`, ele é lido e vai para `uf=__HIVE_DEFAULT_PARTITION__`. Ao descartar o `BRASIL`, o conversor confere o número de linhas dele com a soma das UFs e do `BR`; se divergir, registra um aviso com as três contagens e mantém só as UFs e o `BR`. Assim somar o lake inteiro conta cada linha uma vez. Um lake gerado antes da correção tem os Parquets do `BRASIL` em `uf=__HIVE_DEFAULT_PARTITION__` e as linhas em dobro: apague `tse/votacao-munzona/` e reconverta (veja o `CHANGELOG.md`). Evidência (conferida em 2026-11-10): em 2018 o `BRASIL` tem 8.680.108 linhas, as UFs somam 8.586.508 e o `BR` 93.600 (o `BRASIL` é a soma dos dois), e o lake passa a ter essa soma uma vez; em 2020 e 2024 o `BRASIL` iguala a soma das UFs (983.614 e 717.288).
- **Colunas de diploma mudam de nome em 2020.** A fonte chama `CD/DS_SITUACAO_DIPLOMA` no arquivo de 2018 (o LEIAME a descreve como situação "com relação à diplomação") e `CD/DS_SITUACAO_DCONST_DIPLOMA` de 2020 em diante ("processo de desconstituição do diploma"). São a mesma coluna do layout (posições 31 e 32, mesma aplicabilidade a partir de 2024, e o arquivo de 2018 só traz `-3`/`#NE`), e o lake as une em `codigo_situacao_desconstituicao_diploma` e `descricao_situacao_desconstituicao_diploma`; ao juntar os anos não há mais coluna a renomear.
- **Votos válidos.** Some `quantidade_votos_nominais_validos` (ou filtre `nome_tipo_destinacao_votos = "Válido"`); `quantidade_votos_nominais` inclui votos anulados.
- **Marcadores da fonte.** Segundo o LEIAME, `#NULO` indica campo em branco (`-1` nos numéricos), `#NE` indica informação não registrada naquele ano (`-3`); a escrita varia entre arquivos (`#NULO#` em 2018 e `#NULO` em 2024). No lake tipado, `#NULO`, `#NULO#` e `-1` viram nulo no nome social e na federação (número, nome, sigla e composição). Nas colunas de código de domínio fechado e na descrição que as acompanha (situação da candidatura, detalhe, julgamento, cassação, diploma e situação de totalização) ficam literais, porque são a legenda: `-3`/`#NE` (não existe naquele ano), `-1`/`#NULO` (em branco).
- **Voto em trânsito.** `voto_em_transito` (`S`/`N`) separa os votos em trânsito; a chave acima não o inclui e não houve linha repetida nas amostras.

## Exemplos

Votos nominais válidos por partido para vereador em 2024 (a soma é feita em `Int64`, porque a coluna é `int32`):

```python
import polars as pl

votos = pl.scan_parquet(
    "lake/tse/votacao-munzona/ano=2024/*/*.parquet", hive_partitioning=True
)
resumo = (
    votos.filter(pl.col("descricao_cargo") == "Vereador")
    .group_by("sigla_partido")
    .agg(
        pl.col("quantidade_votos_nominais_validos").cast(pl.Int64).sum().alias("votos")
    )
    .sort("votos", descending=True)
    .collect()
)
```

## Referências

- Conjunto de 2024: https://dadosabertos.tse.jus.br/dataset/resultados-2024 (há um por ano, `resultados-<ano>`)
- Repositório de dados eleitorais (CDN): https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_candidato_munzona/
- Layout: `leiame.pdf` dentro de cada ZIP
