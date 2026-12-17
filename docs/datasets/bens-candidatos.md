---
dataset:
  id: "bens-candidatos"
  fonte: "tse"
  titulo: "Bens de candidatos (bem_candidato)"
  resumo: "Bens patrimoniais declarados por cada candidatura no registro, um item por linha, com tipo, descrição, valor e data da última atualização."
  orgao: "Tribunal Superior Eleitoral (TSE)"
  pagina_oficial: "https://dadosabertos.tse.jus.br/dataset/candidatos-2024"
  licenca: "Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos; o LEIAME dos arquivos avisa que CPF, e-mail e outros dados pessoais de candidatos podem vir ocultos (veja os cuidados de uso)."
  periodicidade: "diária segundo o portal de dados abertos (extração com data de geração em cada arquivo)"
  cobertura: {inicio: "2018", fim: 2026}
  unidade: "um bem declarado por uma candidatura"
  granularidade: {espacial: "unidade eleitoral (município, UF ou nacional), com UF", temporal: "eleição (ano)"}
  formato_bruto: "ZIP por ano com um CSV por UF, mais os consolidados BR e BRASIL; CSV em Latin-1 (ISO-8859-1), separador ponto e vírgula, todos os campos entre aspas duplas (inclusive os numéricos), uma linha de cabeçalho"
  lake: {estado: convertido, particoes: ["ano", "uf"], chave: ["ano", "sequencial_candidato", "numero_ordem_bem"], colunas: 19}
  unidades_de_medida: {valor_bem: "R$ (decimal com duas casas)"}
  dados_pessoais:
    - {coluna: "sequencial_candidato", categoria: "identificador da pessoa candidata"}
    - {coluna: "descricao_bem", categoria: "texto livre sobre o patrimônio da pessoa (pode conter endereços, matrículas e nomes)"}
    - {coluna: "valor_bem", categoria: "patrimônio declarado"}
  eras: []
  revisado_em: 2026-11-10
  versao_fetcher: 0.3.3
---

# Bens de candidatos (bem_candidato)

## Resumo

Declaração de bens que acompanha o registro de candidatura (arquivo `bem_candidato`): cada linha é um bem de uma candidatura, ligado ao cadastro de candidatos por `sequencial_candidato`. Serve para somar o patrimônio declarado por pessoa, cargo ou partido.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `tse/bens-candidatos` |
| Órgão | Tribunal Superior Eleitoral (TSE) |
| Página oficial | https://dadosabertos.tse.jus.br/dataset/candidatos-2024 |
| Licença | Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos; o LEIAME dos arquivos avisa que CPF, e-mail e outros dados pessoais de candidatos podem vir ocultos (veja os cuidados de uso). |
| Periodicidade | diária segundo o portal de dados abertos (extração com data de geração em cada arquivo) |
| Cobertura | 2018 a 2026 |
| Unidade (uma linha) | um bem declarado por uma candidatura |
| Granularidade | espacial: unidade eleitoral (município, UF ou nacional), com UF; temporal: eleição (ano) |
| Formato bruto | ZIP por ano com um CSV por UF, mais os consolidados BR e BRASIL; CSV em Latin-1 (ISO-8859-1), separador ponto e vírgula, todos os campos entre aspas duplas (inclusive os numéricos), uma linha de cabeçalho |
| Estado no lake | convertido |
| Partições | `ano`, `uf` |
| Chave | `ano`, `sequencial_candidato`, `numero_ordem_bem` |
| Colunas | 19 |
| Unidades de medida | `valor_bem`: R$ (decimal com duas casas) |
| Dados pessoais | `sequencial_candidato` (identificador da pessoa candidata); `descricao_bem` (texto livre sobre o patrimônio da pessoa (pode conter endereços, matrículas e nomes)); `valor_bem` (patrimônio declarado) |
| Eras | nenhuma |
| Revisado em | 2026-11-10 |
| Versão do fetcher | 0.3.3 |

## Origem e coleta

- O fetcher baixa `bem_candidato_<ano>.zip` do CDN (`https://cdn.tse.jus.br/estatistica/sead/odsele/bem_candidato/`). No bruto o nome é o da fonte, com manifesto ao lado.
- Dentro do ZIP: `leiame.pdf` (descartado), um CSV por UF (`bem_candidato_<ano>_<UF>.csv`), o consolidado `bem_candidato_<ano>_BRASIL.csv` e, em 2018, 2022 e 2026, o `BR` das candidaturas nacionais.
- Conferido em 2026-11-10 pela listagem do bruto: ZIPs de 2018, 2020, 2022, 2024 e 2026. O fetcher aceita desde 2006.

## Conteúdo

- Unidade de análise: um bem; a chave `ano`, `sequencial_candidato` e `numero_ordem_bem` é única nos arquivos por UF conferidos (2.189.264 linhas distintas em 2.189.264).
- Cobertura conferida (arquivo `BRASIL`, linhas): 2018: 93.527; 2020: 1.015.279; 2022: 92.559; 2024: 911.317; 2026: 77.446.
- Cabeçalho de 19 colunas igual em todos os anos conferidos; nenhuma quebra de layout.
- Nulos (texto do lake anterior, 2.190.168 linhas, conferido em 2026-12-17): a fonte não deixa campo em branco, e usa os marcadores `#NULO#` (47.977 linhas) e `#NULO` (338) na descrição do bem, que viram nulo no lake tipado, além de `NÃO INFORMADO` (1 linha, mantido). Há 100 descrições só com espaços, mantidas. Nenhuma data ou valor falhou na conversão.

## Variáveis

Descrições do LEIAME oficial do TSE (bem_candidato); onde o texto não define a variável, a célula diz "não informado pela fonte". As colunas são tipadas (data, inteiro, decimal, texto); a coluna Tipo é a do lake.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao` | `DT_GERACAO` | data | Data em que o TSE extraiu os dados para gerar o arquivo. Muda a cada regeração do arquivo, mesmo sem mudança nos dados; não é data de referência. | — | 2018 a 2026 |
| `hora_geracao` | `HH_GERACAO` | texto | Hora da extração (HH:MM:SS, horário de Brasília), que acompanha data_geracao. Fica texto porque o contrato não tem tipo só de hora. | — | 2018 a 2026 |
| `ano_eleicao` | `ANO_ELEICAO` | inteiro | Ano de referência da eleição (quatro dígitos). | ano | 2018 a 2026 |
| `codigo_tipo_eleicao` | `CD_TIPO_ELEICAO` | texto | Código do tipo de eleição: 1 (suplementar), 2 (ordinária) ou 3 (consulta popular). | — | 2018 a 2026 |
| `nome_tipo_eleicao` | `NM_TIPO_ELEICAO` | texto | Nome do tipo de eleição, como a fonte publica (a grafia varia entre arquivos). | — | 2018 a 2026 |
| `codigo_eleicao` | `CD_ELEICAO` | texto | Código único da eleição no âmbito da Justiça Eleitoral (uma eleição ordinária ou suplementar de um ano). | — | 2018 a 2026 |
| `descricao_eleicao` | `DS_ELEICAO` | texto | Descrição da eleição, como a fonte publica (por exemplo, Eleições Municipais 2024; a caixa varia entre arquivos). | — | 2018 a 2026 |
| `data_eleicao` | `DT_ELEICAO` | data | Data em que a eleição ocorreu. | — | 2018 a 2026 |
| `sigla_uf` | `SG_UF` | texto | Sigla da unidade da federação da candidatura ou da eleição (duas letras). Vale também BR (âmbito nacional), VT (voto em trânsito) e ZZ (exterior), segundo o LEIAME. | — | 2018 a 2026 |
| `sigla_unidade_eleitoral` | `SG_UE` | texto | Sigla da unidade eleitoral da candidatura: a sigla da UF (eleição estadual), BR (nacional) ou o código TSE do município (eleição municipal, até cinco dígitos). | — | 2018 a 2026 |
| `nome_unidade_eleitoral` | `NM_UE` | texto | Nome da unidade eleitoral: Brasil (nacional), o nome da UF (estadual) ou o nome do município (municipal). | — | 2018 a 2026 |
| `sequencial_candidato` | `SQ_CANDIDATO` | texto | Sequencial da candidatura, gerado pelos sistemas eleitorais para cada eleição (11 ou 12 dígitos). Liga candidatos, bens, votação e prestação de contas dentro do mesmo ano; não é o número de urna. | — | 2018 a 2026 |
| `numero_ordem_bem` | `NR_ORDEM_BEM_CANDIDATO` | inteiro | Posição do bem na sequência de bens declarados pela candidatura (1, 2, 3...). | — | 2018 a 2026 |
| `codigo_tipo_bem` | `CD_TIPO_BEM_CANDIDATO` | texto | Código do tipo do bem patrimonial declarado (por exemplo, 21 veículo automotor, 12 casa, 13 terreno). | — | 2018 a 2026 |
| `descricao_tipo_bem` | `DS_TIPO_BEM_CANDIDATO` | texto | Descrição do tipo do bem patrimonial declarado, como a fonte publica. | — | 2018 a 2026 |
| `descricao_bem` | `DS_BEM_CANDIDATO` | texto | Descrição detalhada do bem, texto livre da candidatura (pode ter quebra de linha). Os marcadores #NULO e #NULO# (sem descrição) viram nulo. | — | 2018 a 2026 |
| `valor_bem` | `VR_BEM_CANDIDATO` | decimal | Valor do bem declarado, em reais, com duas casas decimais. | R$ | 2018 a 2026 |
| `data_ultima_atualizacao_bem` | `DT_ULT_ATUAL_BEM_CANDIDATO` | data | Data da última atualização do bem no sistema de candidaturas. | — | 2018 a 2026 |
| `hora_ultima_atualizacao_bem` | `HH_ULT_ATUAL_BEM_CANDIDATO` | texto | Hora (HH:MM:SS) da última atualização do bem, que acompanha data_ultima_atualizacao_bem. | — | 2018 a 2026 |

## No lake

- Dataset `tse/bens-candidatos`, particionado por `ano` e `uf`, um Parquet por CSV de origem.
- `ano` e `uf` vêm do nome do membro; o `BR` vai para `uf=br` e o `BRASIL` só é lido se o ZIP não tiver os arquivos por UF (então vai para `uf=__HIVE_DEFAULT_PARTITION__`).
- O Parquet é tipado (`quantilica.schema_version` 2), guiado por um contrato de colunas (`contratos/bens-candidatos.columns.toml`, empacotado com o fetcher): nomes por extenso (`VR_BEM_CANDIDATO` vira `valor_bem`), datas `DD/MM/AAAA` como `date`, `valor_bem` como `decimal(18,2)` (vírgula decimal da fonte), ordem do bem como `int32`; códigos e o sequencial da candidatura ficam texto. Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar, e um valor que não converte vira nulo até 0,1% das linhas (`quantilica.cast_nulls` no rodapé). Leitura em Latin-1; os campos de descrição com quebra de linha entre aspas são lidos corretamente: o `bem_candidato_2024_BRASIL.csv` tem 936.515 linhas físicas e 911.317 registros, e o lake tem 911.317.
- O esquema de referência (`bens-candidatos.schema.json`) tem 19 colunas e vem do Parquet tipado.

## Cuidados de uso

- **Dupla contagem (corrigida; lake gerado até a versão 0.3.3 ainda tem).** O ZIP traz um CSV por UF, o `BR` (registros de âmbito nacional, quando existe) e o `BRASIL` (consolidado que repete as UFs e o `BR`). O conversor atual não lê o `BRASIL` quando o ZIP tem os arquivos por UF: lê as UFs (`uf=<sigla>`) e o `BR` (`uf=br`, com `sigla_uf` = `BR`); se o ZIP só tiver o `BRASIL`, ele é lido e vai para `uf=__HIVE_DEFAULT_PARTITION__`. Ao descartar o `BRASIL`, o conversor confere o número de linhas dele com a soma das UFs e do `BR`; se divergir, registra um aviso com as três contagens e mantém só as UFs e o `BR`. Assim somar o lake inteiro conta cada linha uma vez. Um lake gerado antes da correção tem os Parquets do `BRASIL` em `uf=__HIVE_DEFAULT_PARTITION__` e as linhas em dobro: apague `tse/bens-candidatos/` e reconverta (veja o `CHANGELOG.md`). Evidência (conferida em 2026-11-10 com o conversor atual): em 2018 o `BRASIL` tem 93.527 linhas, as UFs somam 93.212 e o `BR` 315, e o lake passa a ter 93.527; em 2020 e 2024 o `BRASIL` iguala a soma das UFs.
- **Valor em reais.** `valor_bem` é `decimal(18,2)` e já vem em reais, sem conversão: a fonte publica `dígitos,dd` com vírgula decimal e sem separador de milhar, em todas as linhas conferidas (2.190.168; nenhuma falha de conversão).
- **Soma por pessoa.** Um bem pode ser declarado em mais de uma eleição pela mesma pessoa; some por `sequencial_candidato` dentro de um `ano`, nunca entre anos. O `sequencial_candidato` muda a cada eleição.
- **Descrição livre.** `descricao_bem` é texto digitado pela pessoa candidata e traz, por exemplo, percentuais de participação ("1/3 do imóvel") e aplicações financeiras; o valor não é padronizado.
- **Marcadores da fonte.** `#NULO` e `#NULO#` (descrição em branco) viram nulo em `descricao_bem`; a escrita varia entre arquivos, e a fonte usa as duas.

## Exemplos

Patrimônio declarado mediano das candidaturas ordinárias de 2022 (soma dos bens por candidatura):

```python
import polars as pl

bens = pl.scan_parquet(
    "lake/tse/bens-candidatos/ano=2022/*/*.parquet", hive_partitioning=True
)
patrimonio = (
    bens.filter(pl.col("codigo_tipo_eleicao") == "2")
    .group_by("sequencial_candidato")
    .agg(pl.col("valor_bem").sum().alias("patrimonio"))
    .select(pl.col("patrimonio").median())
    .collect()
)
```

Na conversão local de 2026-11-10 o resultado foi R$ 275.900,00 para 18.244 candidaturas.

## Referências

- Conjunto de 2024: https://dadosabertos.tse.jus.br/dataset/candidatos-2024
- Repositório de dados eleitorais (CDN): https://cdn.tse.jus.br/estatistica/sead/odsele/bem_candidato/
- Layout: `leiame.pdf` dentro de cada ZIP
