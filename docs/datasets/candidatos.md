---
dataset:
  id: "candidatos"
  fonte: "tse"
  titulo: "Candidatos (consulta_cand)"
  resumo: "Candidaturas registradas nas eleições, uma linha por pessoa candidata, cargo e turno, com partido, federação, coligação, perfil declarado e resultado da totalização."
  orgao: "Tribunal Superior Eleitoral (TSE)"
  pagina_oficial: "https://dadosabertos.tse.jus.br/dataset/candidatos-2024"
  licenca: "Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos; o LEIAME dos arquivos avisa que CPF, e-mail e outros dados pessoais de candidatos podem vir ocultos (veja os cuidados de uso)."
  periodicidade: "diária segundo o portal de dados abertos (extração com data de geração em cada arquivo)"
  cobertura: {inicio: "2018", fim: 2026}
  unidade: "uma candidatura (pessoa candidata em uma eleição, cargo, unidade eleitoral e turno)"
  granularidade: {espacial: "unidade eleitoral (município, UF ou nacional), com UF", temporal: "eleição (ano e turno)"}
  formato_bruto: "ZIP por ano com um CSV por UF, mais os consolidados BR e BRASIL; CSV em Latin-1 (ISO-8859-1), separador ponto e vírgula, todos os campos entre aspas duplas (inclusive os numéricos), uma linha de cabeçalho"
  lake: {estado: convertido, particoes: ["ano", "uf"], chave: ["ano", "numero_turno", "sequencial_candidato"], colunas: 51}
  unidades_de_medida: null
  dados_pessoais:
    - {coluna: "cpf_candidato", categoria: "CPF"}
    - {coluna: "nome_candidato", categoria: "nome"}
    - {coluna: "nome_urna_candidato", categoria: "nome"}
    - {coluna: "nome_social_candidato", categoria: "nome social"}
    - {coluna: "email_candidato", categoria: "e-mail (na prática sempre \"NÃO DIVULGÁVEL\")"}
    - {coluna: "data_nascimento", categoria: "data de nascimento"}
    - {coluna: "numero_titulo_eleitoral_candidato", categoria: "título de eleitor"}
    - {coluna: "sigla_uf_nascimento", categoria: "naturalidade"}
    - {coluna: "codigo_genero", categoria: "gênero"}
    - {coluna: "descricao_genero", categoria: "gênero"}
    - {coluna: "codigo_cor_raca", categoria: "cor/raça (dado sensível)"}
    - {coluna: "descricao_cor_raca", categoria: "cor/raça (dado sensível)"}
    - {coluna: "codigo_estado_civil", categoria: "estado civil"}
    - {coluna: "descricao_estado_civil", categoria: "estado civil"}
    - {coluna: "codigo_grau_instrucao", categoria: "escolaridade"}
    - {coluna: "descricao_grau_instrucao", categoria: "escolaridade"}
    - {coluna: "codigo_ocupacao", categoria: "ocupação"}
    - {coluna: "descricao_ocupacao", categoria: "ocupação"}
    - {coluna: "sequencial_candidato", categoria: "identificador da pessoa candidata"}
  eras:
    - {desde: "2022", mudanca: "o cabeçalho passa de 50 para 51 colunas: entra `NR_CNPJ_CANDIDATO` (`cnpj_candidato` no lake); nos anos anteriores a coluna não existe no Parquet"}
    - {desde: "2024", mudanca: "`codigo_situacao_candidatura` e `descricao_situacao_candidatura` deixam de ser preenchidas (`-3`/`#NE`) e `cpf_candidato` passa a vir `-4` (dado pessoal não divulgável, literal no lake) em todas as linhas"}
  revisado_em: 2026-11-10
  versao_fetcher: 0.3.3
---

# Candidatos (consulta_cand)

## Resumo

Cadastro das candidaturas registradas na Justiça Eleitoral a cada eleição, publicado pelo TSE no repositório de dados eleitorais (arquivo `consulta_cand`). Cada linha é uma candidatura com os dados do registro (cargo, número, nome, partido, federação, coligação), o perfil declarado (idade, gênero, escolaridade, estado civil, cor/raça, ocupação) e a situação de totalização (eleito, suplente, não eleito, 2º turno). Serve para contar candidaturas por cargo, partido, gênero ou escolaridade e como tabela de ligação (`sequencial_candidato`) com os bens, a votação e a prestação de contas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `tse/candidatos` |
| Órgão | Tribunal Superior Eleitoral (TSE) |
| Página oficial | https://dadosabertos.tse.jus.br/dataset/candidatos-2024 |
| Licença | Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos; o LEIAME dos arquivos avisa que CPF, e-mail e outros dados pessoais de candidatos podem vir ocultos (veja os cuidados de uso). |
| Periodicidade | diária segundo o portal de dados abertos (extração com data de geração em cada arquivo) |
| Cobertura | 2018 a 2026 |
| Unidade (uma linha) | uma candidatura (pessoa candidata em uma eleição, cargo, unidade eleitoral e turno) |
| Granularidade | espacial: unidade eleitoral (município, UF ou nacional), com UF; temporal: eleição (ano e turno) |
| Formato bruto | ZIP por ano com um CSV por UF, mais os consolidados BR e BRASIL; CSV em Latin-1 (ISO-8859-1), separador ponto e vírgula, todos os campos entre aspas duplas (inclusive os numéricos), uma linha de cabeçalho |
| Estado no lake | convertido |
| Partições | `ano`, `uf` |
| Chave | `ano`, `numero_turno`, `sequencial_candidato` |
| Colunas | 51 |
| Unidades de medida | — |
| Dados pessoais | `cpf_candidato` (CPF); `nome_candidato` (nome); `nome_urna_candidato` (nome); `nome_social_candidato` (nome social); `email_candidato` (e-mail (na prática sempre "NÃO DIVULGÁVEL")); `data_nascimento` (data de nascimento); `numero_titulo_eleitoral_candidato` (título de eleitor); `sigla_uf_nascimento` (naturalidade); `codigo_genero` (gênero); `descricao_genero` (gênero); `codigo_cor_raca` (cor/raça (dado sensível)); `descricao_cor_raca` (cor/raça (dado sensível)); `codigo_estado_civil` (estado civil); `descricao_estado_civil` (estado civil); `codigo_grau_instrucao` (escolaridade); `descricao_grau_instrucao` (escolaridade); `codigo_ocupacao` (ocupação); `descricao_ocupacao` (ocupação); `sequencial_candidato` (identificador da pessoa candidata) |
| Eras | 2022: o cabeçalho passa de 50 para 51 colunas: entra `NR_CNPJ_CANDIDATO` (`cnpj_candidato` no lake); nos anos anteriores a coluna não existe no Parquet; 2024: `codigo_situacao_candidatura` e `descricao_situacao_candidatura` deixam de ser preenchidas (`-3`/`#NE`) e `cpf_candidato` passa a vir `-4` (dado pessoal não divulgável, literal no lake) em todas as linhas |
| Revisado em | 2026-11-10 |
| Versão do fetcher | 0.3.3 |

## Origem e coleta

- O fetcher baixa `consulta_cand_<ano>.zip` do CDN de estatísticas eleitorais do TSE (`https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/`), um ZIP por ano eleitoral.
- No bruto o arquivo guarda o nome da fonte, com o manifesto ao lado (`consulta_cand_2024.zip` e `consulta_cand_2024.zip.manifest.json`). Uma versão nova substitui a anterior.
- Dentro do ZIP há `leiame.pdf` (o layout oficial, descartado na conversão), um CSV por UF (`consulta_cand_<ano>_<UF>.csv`, incluindo `DF`), o consolidado `consulta_cand_<ano>_BRASIL.csv` e, nos anos de eleição geral (2018, 2022, 2026), `consulta_cand_<ano>_BR.csv` com as candidaturas de abrangência nacional (Presidente e Vice).
- Conferido em 2026-11-10 pela listagem do bruto: ZIPs de 2018, 2020, 2022, 2024 e 2026. O fetcher aceita anos desde 1994 (a janela padrão do `sync` vai de 2018 ao último ano eleitoral cujos arquivos já existem, hoje 2026); a fonte publica desde 1933.

## Conteúdo

- Unidade de análise: a candidatura, identificada por `sequencial_candidato` dentro da eleição (a chave é única por `ano`, `numero_turno` e `sequencial_candidato` nos arquivos por UF conferidos: 1.102.262 linhas distintas em 1.102.262). O `sequencial_candidato` é um sequencial interno de cada eleição, não o número de urna.
- Cobertura conferida (arquivo `BRASIL`, linhas): 2018: 29.287; 2020: 558.804; 2022: 29.322; 2024: 463.926; 2026: 21.017. As eleições gerais (2018, 2022, 2026) têm de 21 mil a 30 mil candidaturas; as municipais (2020, 2024), meio milhão.
- O arquivo de um ano inclui também as eleições suplementares que a fonte atribui àquele ciclo (`codigo_tipo_eleicao = 1`); em 2024, por exemplo, há `descricao_eleicao` de 2021.
- Eras: o cabeçalho tem 50 colunas em 2018 e 2020 e 51 de 2022 em diante (`NR_CNPJ_CANDIDATO`). Além disso muda o preenchimento: a partir de 2024 a situação do registro não é mais preenchida e o CPF vem oculto; em 2026 o CPF volta a aparecer nos arquivos conferidos (42.028 de 42.034 linhas com 11 dígitos, contando o `BRASIL` e as UFs).
- Nulos (texto do lake anterior, 1.102.361 linhas, conferido em 2026-12-17): a coluna `cnpj_candidato` não existe em 2018 e 2020 (588.091 linhas; o Parquet desses anos não tem a coluna, que fica em `quantilica.missing_columns`); `data_nascimento` vem em branco nas 470 candidaturas com dados não divulgáveis e tem quatro datas com ano de três dígitos na fonte (por exemplo `30/01/0972`), que viram nulo. Os marcadores `#NULO`, `#NULO#` e `-1` (federação, nome social, CNPJ) viram nulo; o `-4` do CPF e do título (dado pessoal não divulgável) fica literal (veja os cuidados de uso).

## Variáveis

Descrições do LEIAME oficial do TSE (consulta_cand, versão de 2024), resumidas; onde o texto não define a variável, a célula diz "não informado pela fonte". As colunas são tipadas (data, inteiro, texto); a coluna Tipo é a do lake. As colunas de partição `ano` e `uf` não fazem parte dos arquivos Parquet e saem do nome do arquivo.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao` | `DT_GERACAO` | data | Data em que o TSE extraiu os dados para gerar o arquivo. Muda a cada regeração do arquivo, mesmo sem mudança nos dados; não é data de referência. | — | 2018 a 2026 |
| `hora_geracao` | `HH_GERACAO` | hora | Hora do dia da extração (horário de Brasília), que acompanha data_geracao. | — | 2018 a 2026 |
| `ano_eleicao` | `ANO_ELEICAO` | inteiro | Ano de referência da eleição (quatro dígitos). | ano | 2018 a 2026 |
| `codigo_tipo_eleicao` | `CD_TIPO_ELEICAO` | texto | Código do tipo de eleição: 1 (suplementar), 2 (ordinária) ou 3 (consulta popular). | — | 2018 a 2026 |
| `nome_tipo_eleicao` | `NM_TIPO_ELEICAO` | texto | Nome do tipo de eleição, como a fonte publica (a grafia varia entre arquivos). | — | 2018 a 2026 |
| `numero_turno` | `NR_TURNO` | inteiro | Número do turno da eleição (1 ou 2). | — | 2018 a 2026 |
| `codigo_eleicao` | `CD_ELEICAO` | texto | Código único da eleição no âmbito da Justiça Eleitoral (uma eleição ordinária ou suplementar de um ano). | — | 2018 a 2026 |
| `descricao_eleicao` | `DS_ELEICAO` | texto | Descrição da eleição, como a fonte publica (por exemplo, Eleições Municipais 2024; a caixa varia entre arquivos). | — | 2018 a 2026 |
| `data_eleicao` | `DT_ELEICAO` | data | Data em que a eleição ocorreu. | — | 2018 a 2026 |
| `tipo_abrangencia` | `TP_ABRANGENCIA` | texto | Abrangência territorial da eleição, por extenso nesta tabela: MUNICIPAL, ESTADUAL ou FEDERAL (na votação por município e zona a mesma informação vem como M, E ou F). | — | 2018 a 2026 |
| `sigla_uf` | `SG_UF` | texto | Sigla da unidade da federação da candidatura ou da eleição (duas letras). Vale também BR (âmbito nacional), VT (voto em trânsito) e ZZ (exterior), segundo o LEIAME. | — | 2018 a 2026 |
| `sigla_unidade_eleitoral` | `SG_UE` | texto | Sigla da unidade eleitoral da candidatura: a sigla da UF (eleição estadual), BR (nacional) ou o código TSE do município (eleição municipal, até cinco dígitos). | — | 2018 a 2026 |
| `nome_unidade_eleitoral` | `NM_UE` | texto | Nome da unidade eleitoral: Brasil (nacional), o nome da UF (estadual) ou o nome do município (municipal). | — | 2018 a 2026 |
| `codigo_cargo` | `CD_CARGO` | texto | Código do cargo disputado (por exemplo, 1 presidente, 11 prefeito, 13 vereador). | — | 2018 a 2026 |
| `descricao_cargo` | `DS_CARGO` | texto | Descrição do cargo disputado, como a fonte publica (a caixa varia entre arquivos). | — | 2018 a 2026 |
| `sequencial_candidato` | `SQ_CANDIDATO` | texto | Sequencial da candidatura, gerado pelos sistemas eleitorais para cada eleição (11 ou 12 dígitos). Liga candidatos, bens, votação e prestação de contas dentro do mesmo ano; não é o número de urna. | — | 2018 a 2026 |
| `numero_candidato` | `NR_CANDIDATO` | inteiro | Número da candidatura na urna (de dois a cinco dígitos; os dois primeiros são o número do partido). | — | 2018 a 2026 |
| `nome_candidato` | `NM_CANDIDATO` | texto | Nome completo da pessoa candidata. | — | 2018 a 2026 |
| `nome_urna_candidato` | `NM_URNA_CANDIDATO` | texto | Nome com que a pessoa candidata aparece na urna. | — | 2018 a 2026 |
| `nome_social_candidato` | `NM_SOCIAL_CANDIDATO` | texto | Nome social da pessoa candidata. Os marcadores #NULO e #NULO# (sem nome social) viram nulo; NÃO DIVULGÁVEL fica como a fonte publica. | — | 2018 a 2026 |
| `cpf_candidato` | `NR_CPF_CANDIDATO` | texto | CPF da pessoa candidata, 11 dígitos sem máscara, zeros à esquerda preservados. O valor -4 significa dado pessoal não divulgável (LEIAME do TSE; é o valor de todas as linhas de alguns arquivos) e fica literal, distinto de vazio. | — | 2018 a 2026 |
| `cnpj_candidato` | `NR_CNPJ_CANDIDATO` | texto | CNPJ da candidatura (14 dígitos sem máscara), que a fonte passou a publicar em 2022. Só existe nos arquivos de 2022 em diante; o marcador #NULO vira nulo. | — | 2022 a 2026 |
| `email_candidato` | `DS_EMAIL` | texto | E-mail da pessoa candidata. A fonte publica sempre NÃO DIVULGÁVEL, que fica literal. | — | 2018 a 2026 |
| `codigo_situacao_candidatura` | `CD_SITUACAO_CANDIDATURA` | texto | Código da situação do registro de candidatura. Só é preenchido até as eleições de 2022; depois vale -3 (#NE: informação não registrada naquele ano, segundo o LEIAME). Legenda da fonte: -3 e os demais códigos ficam literais. | — | 2018 a 2026 |
| `descricao_situacao_candidatura` | `DS_SITUACAO_CANDIDATURA` | texto | Descrição da situação do registro de candidatura (APTO, INAPTO, CADASTRADO). Só é preenchida até 2022; depois vale #NE (informação não registrada naquele ano, segundo o LEIAME), literal. | — | 2018 a 2026 |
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
| `sigla_uf_nascimento` | `SG_UF_NASCIMENTO` | texto | Sigla da UF de nascimento da pessoa candidata (ZZ para nascidos no exterior). Nas candidaturas com dados não divulgáveis a fonte publica o texto Não divulgável, que fica literal. | — | 2018 a 2026 |
| `data_nascimento` | `DT_NASCIMENTO` | data | Data de nascimento da pessoa candidata. Fica nula nas candidaturas com dados não divulgáveis. | — | 2018 a 2026 |
| `numero_titulo_eleitoral_candidato` | `NR_TITULO_ELEITORAL_CANDIDATO` | texto | Número do título de eleitor da pessoa candidata (12 dígitos, zeros à esquerda preservados). O valor -4 significa dado pessoal não divulgável (LEIAME do TSE) e fica literal, distinto de vazio. | — | 2018 a 2026 |
| `codigo_genero` | `CD_GENERO` | texto | Código do gênero: 2 (masculino) ou 4 (feminino); -4 é o valor da fonte para dado pessoal não divulgável, mantido literal. | — | 2018 a 2026 |
| `descricao_genero` | `DS_GENERO` | texto | Descrição do gênero declarado: MASCULINO, FEMININO ou NÃO DIVULGÁVEL (dado pessoal não divulgável, literal). | — | 2018 a 2026 |
| `codigo_grau_instrucao` | `CD_GRAU_INSTRUCAO` | texto | Código do grau de instrução (1 analfabeto, 2 lê e escreve, 3 a 8 do ensino fundamental incompleto ao superior completo); -4 é o valor da fonte para dado pessoal não divulgável, mantido literal. | — | 2018 a 2026 |
| `descricao_grau_instrucao` | `DS_GRAU_INSTRUCAO` | texto | Descrição do grau de instrução, como a fonte publica. | — | 2018 a 2026 |
| `codigo_estado_civil` | `CD_ESTADO_CIVIL` | texto | Código do estado civil (1 solteiro, 3 casado, 5 viúvo, 7 separado judicialmente, 9 divorciado); -4 é o valor da fonte para dado pessoal não divulgável, mantido literal. | — | 2018 a 2026 |
| `descricao_estado_civil` | `DS_ESTADO_CIVIL` | texto | Descrição do estado civil, como a fonte publica. | — | 2018 a 2026 |
| `codigo_cor_raca` | `CD_COR_RACA` | texto | Código da cor/raça autodeclarada (01 branca, 02 preta, 03 parda, 04 amarela, 05 indígena, 06 não informado), com zero à esquerda; -4 é o valor da fonte para dado pessoal não divulgável, mantido literal. | — | 2018 a 2026 |
| `descricao_cor_raca` | `DS_COR_RACA` | texto | Descrição da cor/raça autodeclarada, como a fonte publica. | — | 2018 a 2026 |
| `codigo_ocupacao` | `CD_OCUPACAO` | texto | Código da ocupação declarada (por exemplo, 999 outros); -4 é o valor da fonte para dado pessoal não divulgável, mantido literal. | — | 2018 a 2026 |
| `descricao_ocupacao` | `DS_OCUPACAO` | texto | Descrição da ocupação declarada, como a fonte publica. | — | 2018 a 2026 |
| `codigo_situacao_totalizacao_turno` | `CD_SIT_TOT_TURNO` | texto | Código da situação de totalização da candidatura no turno (por exemplo, 1 eleito, 2 eleito por QP, 3 eleito por média, 4 não eleito, 5 suplente, 6 vai para o 2º turno; -1 é o #NULO numérico da fonte, em branco, mantido literal por fazer par com a descrição). | — | 2018 a 2026 |
| `descricao_situacao_totalizacao_turno` | `DS_SIT_TOT_TURNO` | texto | Descrição da situação de totalização da candidatura no turno (ELEITO, ELEITO POR QP, ELEITO POR MÉDIA, NÃO ELEITO, SUPLENTE, 2º TURNO; #NULO é o campo em branco da fonte, mantido literal por fazer par com o código). | — | 2018 a 2026 |

## No lake

- Dataset `tse/candidatos`, particionado por `ano` e `uf`, um Parquet por CSV de origem (por membro do ZIP).
- `ano` e `uf` vêm do nome do membro (`consulta_cand_2022_SP.csv` dá `ano=2022`, `uf=sp`); o `BR` vai para `uf=br` e o `BRASIL` só é lido se o ZIP não tiver os arquivos por UF (então vai para `uf=__HIVE_DEFAULT_PARTITION__`).
- O Parquet é tipado (`quantilica.schema_version` 2), guiado por um contrato de colunas (`contratos/candidatos.columns.toml`, empacotado com o fetcher): nomes por extenso em vez dos prefixos da fonte (`NR_CPF_CANDIDATO` vira `cpf_candidato`, `DT_NASCIMENTO` vira `data_nascimento`), datas `DD/MM/AAAA` como `date`, números de urna, turno e partido como `int32`; códigos, CPF, CNPJ, título de eleitor e sequenciais ficam texto, com os zeros à esquerda. O CSV é lido em Latin-1 com aspas duplas e campos com quebra de linha tratados.
- Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar (o TSE muda o layout entre eleições: um ano novo com coluna nova exige declará-la). Um valor que não converte vira nulo até 0,1% das linhas do arquivo e, acima disso, derruba a conversão; a contagem fica em `quantilica.cast_nulls` no rodapé.
- O LEIAME (`leiame.pdf`) é ignorado. O esquema de referência (`candidatos.schema.json`) tem 51 colunas e vem do Parquet tipado; a coluna Período das Variáveis diz em quais anos o arquivo de origem tem a coluna.

## Cuidados de uso

- **Dupla contagem (corrigida; lake gerado até a versão 0.3.3 ainda tem).** O ZIP traz um CSV por UF, o `BR` (registros de âmbito nacional, quando existe) e o `BRASIL` (consolidado que repete as UFs e o `BR`). O conversor atual não lê o `BRASIL` quando o ZIP tem os arquivos por UF: lê as UFs (`uf=<sigla>`) e o `BR` (`uf=br`, com `sigla_uf` = `BR`); se o ZIP só tiver o `BRASIL`, ele é lido e vai para `uf=__HIVE_DEFAULT_PARTITION__`. Ao descartar o `BRASIL`, o conversor confere o número de linhas dele com a soma das UFs e do `BR`; se divergir, registra um aviso com as três contagens e mantém só as UFs e o `BR`. Assim somar o lake inteiro conta cada linha uma vez. Um lake gerado antes da correção tem os Parquets do `BRASIL` em `uf=__HIVE_DEFAULT_PARTITION__` e as linhas em dobro: apague `tse/candidatos/` e reconverta (veja o `CHANGELOG.md`). Evidência (conferida em 2026-11-10 com o conversor atual): em 2018 o `BRASIL` tem 29.287 linhas, as UFs somam 29.255 e o `BR` 32, e o lake passa a ter 29.287; em 2020 e 2024 o `BRASIL` tem exatamente a soma das UFs (558.804 e 463.926).
- **Marcadores da fonte.** Segundo o LEIAME, `#NULO` indica campo em branco (`-1` nos numéricos), `#NE` indica informação não registrada naquele ano (`-3`) e `-4` indica dado pessoal não divulgável; a escrita varia entre arquivos (`#NULO#` em 2018 e `#NULO` em 2024). No lake tipado, só o que o LEIAME define como campo em branco (`#NULO`, `#NULO#` e `-1`) vira nulo: nome social, federação (número, nome, sigla e composição) e CNPJ. O que tem significado próprio fica literal: `-4` (dado pessoal não divulgável) no CPF e no título de eleitor, e `NÃO DIVULGÁVEL`. Nas colunas de código de domínio fechado e na descrição que as acompanha (situação do registro, gênero, grau de instrução, estado civil, cor/raça, ocupação e situação de totalização) os marcadores ficam literais, porque são a legenda: `-3` e `#NE` na situação, `-4` e `NÃO DIVULGÁVEL` nos dados não divulgáveis, `-1` e `#NULO` sem totalização. `NÃO DIVULGÁVEL` também fica literal no nome social, no e-mail e, como `Não divulgável`, na UF de nascimento.
- **CPF, título de eleitor e e-mail.** O CPF vem preenchido em 2018, 2020, 2022 e 2026 e `-4` em 2024 (464.356 linhas no lake conferido); `-4` é o valor que o LEIAME dá a dado pessoal não divulgável e fica literal no lake, distinto de campo vazio (que é nulo). O e-mail é sempre `NÃO DIVULGÁVEL` (literal) e o título de eleitor traz o número, salvo `-4` nas 470 candidaturas não divulgáveis. CPF, CNPJ e título são texto de 11, 14 e 12 dígitos, sem máscara. Para candidaturas não divulgáveis o LEIAME diz que os campos textuais pessoais vêm como `NÃO DIVULGÁVEL`, os numéricos como `-4` e a idade e a data de nascimento ficam em branco. Em 2022 há candidaturas com `descricao_genero = NÃO DIVULGÁVEL`.
- **Situação do registro** só existe até 2022; para 2024 em diante use `descricao_situacao_totalizacao_turno`, que também traz `#NULO` para quem ainda não teve apuração (por exemplo suplementares e candidaturas sem votos).
- **Eleições suplementares** estão no arquivo do ciclo ordinário: filtre por `codigo_tipo_eleicao = 2` para só a eleição ordinária.
- **Ano do arquivo e `ano_eleicao`** coincidiram nas 2.204.712 linhas conferidas.

## Exemplos

Candidaturas ordinárias de 2022 por cargo e gênero (cada linha uma vez):

```python
import polars as pl

cand = pl.scan_parquet(
    "lake/tse/candidatos/ano=2022/*/*.parquet", hive_partitioning=True
)
resumo = (
    cand.filter(pl.col("codigo_tipo_eleicao") == "2")
    .group_by("descricao_cargo", "descricao_genero")
    .agg(
        pl.len().alias("candidaturas"),
        pl.col("data_nascimento").dt.year().mean().alias("ano_nascimento_medio"),
    )
    .sort("descricao_cargo", "descricao_genero")
    .collect()
)
```

## Referências

- Conjunto de 2024: https://dadosabertos.tse.jus.br/dataset/candidatos-2024 (há um por ano, `candidatos-<ano>`)
- Repositório de dados eleitorais (CDN): https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/
- Layout: `leiame.pdf` dentro de cada ZIP
- Contato da fonte para dúvidas: estatistica@tse.jus.br (citado no LEIAME)
