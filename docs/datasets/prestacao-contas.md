---
dataset:
  id: "prestacao-contas"
  fonte: "tse"
  titulo: "Prestação de contas eleitorais de candidatos"
  resumo: "Receitas, doadores originários, despesas contratadas e despesas pagas declaradas pelas campanhas, quatro famílias de arquivos reunidas num só dataset, uma linha por lançamento."
  orgao: "Tribunal Superior Eleitoral (TSE)"
  pagina_oficial: "https://dadosabertos.tse.jus.br/dataset/prestacao-de-contas-eleitorais-2024"
  licenca: "Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos."
  periodicidade: "não informado pela fonte (o conjunto não declara frequência de atualização; cada arquivo traz a data de geração)"
  cobertura: {inicio: "2020", fim: 2026}
  unidade: "um lançamento de receita, de doador originário, de despesa contratada ou de despesa paga (o tipo é dado pela partição `tabela`)"
  granularidade: {espacial: "candidatura (com UF); o doador e o fornecedor trazem UF e município próprios", temporal: "lançamento, com data da receita/despesa"}
  formato_bruto: "ZIP nacional por ano com 4 famílias de CSV (`receitas_candidatos`, `receitas_candidatos_doador_originario`, `despesas_contratadas_candidatos`, `despesas_pagas_candidatos`), cada uma com um arquivo por UF, `BR` e `BRASIL`, mais quatro `leiame_*.pdf`; CSV em Latin-1, separador ponto e vírgula, campos entre aspas duplas"
  lake: {estado: convertido, particoes: ["ano", "tabela", "uf"], chave: [], colunas: 102}
  unidades_de_medida: {valor_receita: "R$ (decimal com duas casas)", valor_despesa_contratada: "R$ (decimal com duas casas)", valor_pagamento_despesa: "R$ (decimal com duas casas)"}
  dados_pessoais:
    - {coluna: "cpf_candidato", categoria: "CPF (`-4` nos arquivos conferidos de 2026)"}
    - {coluna: "cpf_vice_candidato", categoria: "CPF"}
    - {coluna: "nome_candidato", categoria: "nome"}
    - {coluna: "cpf_cnpj_doador", categoria: "CPF ou CNPJ do doador"}
    - {coluna: "nome_doador", categoria: "nome do doador"}
    - {coluna: "nome_doador_rfb", categoria: "nome do doador na Receita Federal"}
    - {coluna: "cpf_cnpj_doador_originario", categoria: "CPF ou CNPJ do doador originário"}
    - {coluna: "nome_doador_originario", categoria: "nome"}
    - {coluna: "nome_doador_originario_rfb", categoria: "nome"}
    - {coluna: "cpf_cnpj_fornecedor", categoria: "CPF ou CNPJ do fornecedor"}
    - {coluna: "nome_fornecedor", categoria: "nome do fornecedor"}
    - {coluna: "nome_fornecedor_rfb", categoria: "nome do fornecedor na Receita Federal"}
    - {coluna: "descricao_genero", categoria: "gênero"}
    - {coluna: "descricao_cor_raca", categoria: "cor/raça (dado sensível)"}
    - {coluna: "sequencial_candidato", categoria: "identificador da pessoa candidata"}
    - {coluna: "descricao_receita", categoria: "texto livre"}
    - {coluna: "descricao_despesa", categoria: "texto livre"}
  eras: []
  revisado_em: 2026-11-10
  versao_fetcher: 0.3.3
---

# Prestação de contas eleitorais de candidatos

## Resumo

Prestação de contas de campanha dos candidatos, publicada pelo TSE como um ZIP nacional por ano com quatro famílias de arquivos: receitas, doadores originários das receitas, despesas contratadas e despesas pagas. O conversor grava os quatro num único dataset, separados pela partição `tabela` (`receitas`, `doador-originario`, `despesas-contratadas`, `despesas-pagas`); cada tabela tem só as suas colunas (60, 23, 53 e 28), e o esquema de referência é a união delas (102). Serve para totalizar o que as campanhas arrecadaram e gastaram, por candidato, partido, doador ou fornecedor.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `tse/prestacao-contas` |
| Órgão | Tribunal Superior Eleitoral (TSE) |
| Página oficial | https://dadosabertos.tse.jus.br/dataset/prestacao-de-contas-eleitorais-2024 |
| Licença | Creative Commons Attribution (CC BY), conforme os conjuntos no portal de dados abertos do TSE: http://www.opendefinition.org/licenses/cc-by. Nenhuma restrição de coleta ou de redistribuição foi encontrada nas páginas dos conjuntos. |
| Periodicidade | não informado pela fonte (o conjunto não declara frequência de atualização; cada arquivo traz a data de geração) |
| Cobertura | 2020 a 2026 |
| Unidade (uma linha) | um lançamento de receita, de doador originário, de despesa contratada ou de despesa paga (o tipo é dado pela partição `tabela`) |
| Granularidade | espacial: candidatura (com UF); o doador e o fornecedor trazem UF e município próprios; temporal: lançamento, com data da receita/despesa |
| Formato bruto | ZIP nacional por ano com 4 famílias de CSV (`receitas_candidatos`, `receitas_candidatos_doador_originario`, `despesas_contratadas_candidatos`, `despesas_pagas_candidatos`), cada uma com um arquivo por UF, `BR` e `BRASIL`, mais quatro `leiame_*.pdf`; CSV em Latin-1, separador ponto e vírgula, campos entre aspas duplas |
| Estado no lake | convertido |
| Partições | `ano`, `tabela`, `uf` |
| Chave | — |
| Colunas | 102 |
| Unidades de medida | `valor_receita`: R$ (decimal com duas casas); `valor_despesa_contratada`: R$ (decimal com duas casas); `valor_pagamento_despesa`: R$ (decimal com duas casas) |
| Dados pessoais | `cpf_candidato` (CPF (`-4` nos arquivos conferidos de 2026)); `cpf_vice_candidato` (CPF); `nome_candidato` (nome); `cpf_cnpj_doador` (CPF ou CNPJ do doador); `nome_doador` (nome do doador); `nome_doador_rfb` (nome do doador na Receita Federal); `cpf_cnpj_doador_originario` (CPF ou CNPJ do doador originário); `nome_doador_originario` (nome); `nome_doador_originario_rfb` (nome); `cpf_cnpj_fornecedor` (CPF ou CNPJ do fornecedor); `nome_fornecedor` (nome do fornecedor); `nome_fornecedor_rfb` (nome do fornecedor na Receita Federal); `descricao_genero` (gênero); `descricao_cor_raca` (cor/raça (dado sensível)); `sequencial_candidato` (identificador da pessoa candidata); `descricao_receita` (texto livre); `descricao_despesa` (texto livre) |
| Eras | nenhuma |
| Revisado em | 2026-11-10 |
| Versão do fetcher | 0.3.3 |

## Origem e coleta

- O fetcher baixa `prestacao_de_contas_eleitorais_candidatos_<ano>.zip` do CDN (`https://cdn.tse.jus.br/estatistica/sead/odsele/prestacao_contas/`). Desde 2020 o TSE publica um arquivo nacional único por ano; os arquivos antigos por UF (`despesas_candidato_2020_RJ.zip`) foram removidos do CDN e respondem 404. Os anos anteriores a 2020 não são baixados (`first_year = 2020`).
- No bruto o nome é o da fonte, com manifesto ao lado (de 0,4 a 1,4 GB cada).
- Cada ZIP traz 4 `leiame_*.pdf` (descartados) e, para cada família, um CSV por UF, o `BR` e o `BRASIL`. Conferido em 2026-11-10 pela listagem do bruto e pelo índice interno dos ZIPs: 2020 (112 membros, 4,99 GB só nas despesas contratadas), 2022 (120), 2024 (112) e 2026 (o membro `despesas_contratadas_candidatos_2026_BRASIL.csv` tem 1,09 GB).
- O pacote do portal tem ainda órgãos partidários, CNPJ de campanha, extratos bancários e FEFC/FP; o fetcher não baixa esses.

## Conteúdo

- Unidade de análise: o lançamento. Em `receitas` e `doador originario`, uma receita (`sequencial_receita`); em `despesas contratadas` e `pagas`, uma despesa (`sequencial_despesa`; as pagas têm também `sequencial_parcelamento_despesa`).
- Cobertura: eleições de 2020, 2022, 2024 e 2026 (bruto conferido em 2026-11-10). 2026 reflete a prestação em andamento, com `tipo_prestacao_contas` `PARCIAL`, `FINAL` e `RELATÓRIO FINANCEIRO` na amostra.
- Layout: os cabeçalhos de cada família são idênticos em 2020, 2022, 2024 e 2026 (conferidos nos índices e no cabeçalho de um membro de cada ano); não há quebra de layout.
- Nulos e chave: só amostra (membros do Acre de 2026). `data_receita` e `data_despesa` têm nulos (39 de 3.005 e 95 de 22.427 linhas); `sequencial_receita` não é único (2.928 distintos em 3.005 linhas), e `sequencial_despesa` também não (18.456 em 22.427 nas contratadas e 18.040 em 23.061 nas pagas), então não há chave verificada.
- Nulos pelos marcadores (texto do lake anterior, 30.888.262 linhas nas quatro tabelas, conferido em 2026-12-17): `sequencial_receita` e `data_receita` vêm como `-1` e em branco nos lançamentos sem receita (1.157.288 `-1`); `sequencial_despesa` vem `-1` em 386.006 despesas contratadas; as colunas do doador e do fornecedor (CPF/CNPJ, nome, município, partido, CNAE) vêm `-1`, `#NULO` ou `#NULO#` quando o doador ou o fornecedor não é de determinado tipo, e viram nulo no lake tipado. O CPF do candidato e o do vice vêm `-4` (dado pessoal não divulgável, segundo o LEIAME) em 8.583.766 linhas e ficam literais no lake tipado, distintos de campo vazio.

## Variáveis

Descrições dos quatro `leiame_*.pdf` oficiais do TSE; as tabelas (partição `tabela`) são `receitas`, `doador-originario` (doador originário), `despesas-contratadas` e `despesas-pagas`. Onde o LEIAME não define a variável, a célula diz "não informado pela fonte". As colunas são tipadas (data, inteiro, decimal, texto); a coluna Tipo é a do lake e a descrição diz em que tabelas a coluna existe, quando não é em todas.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao` | `DT_GERACAO` | data | Data em que o TSE extraiu os dados para gerar o arquivo. Muda a cada regeração do arquivo, mesmo sem mudança nos dados; não é data de referência. | — | 2020 a 2026 |
| `hora_geracao` | `HH_GERACAO` | texto | Hora da extração (HH:MM:SS, horário de Brasília), que acompanha data_geracao. Fica texto porque o contrato não tem tipo só de hora. | — | 2020 a 2026 |
| `ano_eleicao` | `AA_ELEICAO` | inteiro | Ano de referência da eleição (quatro dígitos). O cabeçalho do CSV chama a coluna AA_ELEICAO. | ano | 2020 a 2026 |
| `codigo_tipo_eleicao` | `CD_TIPO_ELEICAO` | texto | Código do tipo de eleição: 1 (suplementar), 2 (ordinária) ou 3 (consulta popular). | — | 2020 a 2026 |
| `nome_tipo_eleicao` | `NM_TIPO_ELEICAO` | texto | Nome do tipo de eleição, como a fonte publica (Ordinária, Suplementar; a caixa varia entre tabelas). | — | 2020 a 2026 |
| `codigo_eleicao` | `CD_ELEICAO` | texto | Código único da eleição no âmbito da Justiça Eleitoral (uma eleição ordinária ou suplementar de um ano). | — | 2020 a 2026 |
| `descricao_eleicao` | `DS_ELEICAO` | texto | Descrição da eleição, como a fonte publica (por exemplo, Eleições Municipais 2024; a caixa varia entre arquivos). | — | 2020 a 2026 |
| `data_eleicao` | `DT_ELEICAO` | data | Data em que a eleição ocorreu. | — | 2020 a 2026 |
| `numero_ultimo_turno` | `ST_TURNO` | inteiro | Último turno em que a candidatura prestadora de contas concorreu (1 ou 2); define o prazo da prestação. O cabeçalho do CSV chama a coluna ST_TURNO. | — | 2020 a 2026 |
| `tipo_prestacao_contas` | `TP_PRESTACAO_CONTAS` | texto | Tipo de entrega da prestação de contas, por extenso: Final, Parcial, Relatório Financeiro ou Regularização da Omissão (a caixa varia entre tabelas). | — | 2020 a 2026 |
| `data_prestacao_contas` | `DT_PRESTACAO_CONTAS` | data | Data de entrega da prestação de contas ao TSE (pré-definida conforme o tipo de entrega). | — | 2020 a 2026 |
| `sequencial_prestador_contas` | `SQ_PRESTADOR_CONTAS` | texto | Sequencial do prestador de contas (10 dígitos), gerado pelos sistemas eleitorais para cada eleição. Identifica a prestação de contas da candidatura e liga as quatro tabelas. | — | 2020 a 2026 |
| `sigla_uf` | `SG_UF` | texto | Sigla da UF de abrangência do prestador de contas (duas letras; BR para âmbito nacional, ZZ para exterior). | — | 2020 a 2026 |
| `sigla_unidade_eleitoral` | `SG_UE` | texto | Sigla da unidade eleitoral da candidatura: a sigla da UF (eleição estadual), BR (nacional) ou o código TSE do município (eleição municipal, até cinco dígitos). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `nome_unidade_eleitoral` | `NM_UE` | texto | Nome da unidade eleitoral: Brasil (nacional), o nome da UF (estadual) ou o nome do município (municipal). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `cnpj_prestador_conta` | `NR_CNPJ_PRESTADOR_CONTA` | texto | CNPJ da campanha da candidatura prestadora de contas, 14 dígitos sem máscara, cadastrado na Receita Federal. Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `codigo_cargo` | `CD_CARGO` | texto | Código do cargo disputado (por exemplo, 1 presidente, 11 prefeito, 13 vereador). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `descricao_cargo` | `DS_CARGO` | texto | Descrição do cargo disputado, como a fonte publica (a caixa varia entre arquivos). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `sequencial_candidato` | `SQ_CANDIDATO` | texto | Sequencial da candidatura, gerado pelos sistemas eleitorais para cada eleição (11 ou 12 dígitos). Liga candidatos, bens, votação e prestação de contas dentro do mesmo ano; não é o número de urna. Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `numero_candidato` | `NR_CANDIDATO` | inteiro | Número da candidatura na urna (de dois a cinco dígitos; os dois primeiros são o número do partido). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `nome_candidato` | `NM_CANDIDATO` | texto | Nome completo da pessoa candidata. Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `cpf_candidato` | `NR_CPF_CANDIDATO` | texto | CPF da pessoa candidata, 11 dígitos sem máscara, zeros à esquerda preservados. O valor -4 significa dado pessoal não divulgável (LEIAME do TSE; é o valor de todas as linhas de alguns arquivos) e fica literal, distinto de vazio. Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `cpf_vice_candidato` | `NR_CPF_VICE_CANDIDATO` | texto | CPF da pessoa candidata a vice ou suplente, 11 dígitos sem máscara. O valor -4 significa dado pessoal não divulgável (LEIAME do TSE) e fica literal, distinto de vazio. Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `numero_partido` | `NR_PARTIDO` | inteiro | Número eleitoral do partido (dois dígitos, por exemplo 13 ou 22). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `sigla_partido` | `SG_PARTIDO` | texto | Sigla do partido, como a fonte publica (até 13 caracteres). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `nome_partido` | `NM_PARTIDO` | texto | Nome do partido, como a fonte publica (a caixa varia entre arquivos). Só nas tabelas receitas e despesas-contratadas. | — | 2020 a 2026 |
| `codigo_fonte_receita` | `CD_FONTE_RECEITA` | texto | Código da fonte de recursos da receita (0 fundo partidário, 1 outros recursos, 2 fundo especial de financiamento de campanha; -1 sem informação, literal). Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_fonte_receita` | `DS_FONTE_RECEITA` | texto | Fonte de recursos da receita (FUNDO PARTIDARIO, OUTROS RECURSOS, FUNDO ESPECIAL; #NULO sem informação, literal). Só na tabela receitas. | — | 2020 a 2026 |
| `codigo_origem_receita` | `CD_ORIGEM_RECEITA` | texto | Código da origem da receita, que é o código da conta DRD (Descrição de Receitas e Despesas) informado pelo prestador; -1 é o #NULO numérico da fonte (em branco), mantido literal por fazer par com a descrição. Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_origem_receita` | `DS_ORIGEM_RECEITA` | texto | Origem da receita conforme o código DRD (por exemplo, Recursos de pessoas físicas, Recursos de partido político); #NULO é o campo em branco da fonte, mantido literal por fazer par com o código. Só na tabela receitas. | — | 2020 a 2026 |
| `codigo_natureza_receita` | `CD_NATUREZA_RECEITA` | texto | Código da natureza do recurso da receita: 1 (financeiro) ou 0 (estimável). Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_natureza_receita` | `DS_NATUREZA_RECEITA` | texto | Natureza do recurso da receita: FINANCEIRO ou ESTIMÁVEL. Só na tabela receitas. | — | 2020 a 2026 |
| `codigo_especie_receita` | `CD_ESPECIE_RECEITA` | texto | Código da espécie do recurso da receita (por exemplo, 1 transferência eletrônica, 19 PIX, 2 estimado quando a natureza é estimável); -1 é o #NULO numérico da fonte (em branco), mantido literal por fazer par com a descrição. Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_especie_receita` | `DS_ESPECIE_RECEITA` | texto | Espécie do recurso da receita (PIX, Transferência eletrônica, Depósito em espécie, Cheque, Estimado...); #NULO é o campo em branco da fonte, mantido literal por fazer par com o código. Só na tabela receitas. | — | 2020 a 2026 |
| `codigo_cnae_doador` | `CD_CNAE_DOADOR` | texto | Código CNAE do doador da receita, só para doador pessoa jurídica (5 dígitos). O marcador -1 vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_cnae_doador` | `DS_CNAE_DOADOR` | texto | Nome da atividade econômica do CNAE do doador. O marcador #NULO vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `cpf_cnpj_doador` | `NR_CPF_CNPJ_DOADOR` | texto | CPF (11 dígitos) ou CNPJ (14 dígitos) do doador da receita, sem máscara. O marcador -1 vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `nome_doador` | `NM_DOADOR` | texto | Nome do doador declarado à Justiça Eleitoral. O marcador #NULO vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `nome_doador_rfb` | `NM_DOADOR_RFB` | texto | Nome do doador cadastrado na Receita Federal. O marcador #NULO vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `codigo_esfera_partidaria_doador` | `CD_ESFERA_PARTIDARIA_DOADOR` | texto | Código da esfera partidária do doador quando é órgão partidário (M municipal, F federal/estadual/distrital, N nacional, Z zonal); -1 é o #NULO numérico da fonte (em branco), mantido literal por fazer par com a descrição. Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_esfera_partidaria_doador` | `DS_ESFERA_PARTIDARIA_DOADOR` | texto | Esfera partidária do doador (Municipal, Federal (Estadual/Distrital), Nacional, Zonal); #NULO é o campo em branco da fonte, mantido literal por fazer par com o código. Só na tabela receitas. | — | 2020 a 2026 |
| `sigla_uf_doador` | `SG_UF_DOADOR` | texto | Sigla da UF do doador (candidatura ou órgão partidário), de acordo com a esfera partidária. O marcador #NULO# vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `codigo_municipio_tse_doador` | `CD_MUNICIPIO_DOADOR` | texto | Código TSE do município do doador de esfera municipal (não é o código do IBGE). O marcador -1 vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `nome_municipio_doador` | `NM_MUNICIPIO_DOADOR` | texto | Nome do município do doador de esfera municipal. O marcador #NULO vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `sequencial_candidato_doador` | `SQ_CANDIDATO_DOADOR` | texto | Sequencial da candidatura doadora, quando o doador é candidato. O marcador -1 vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `numero_candidato_doador` | `NR_CANDIDATO_DOADOR` | inteiro | Número de urna da candidatura doadora. O marcador -1 vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `codigo_cargo_candidato_doador` | `CD_CARGO_CANDIDATO_DOADOR` | texto | Código do cargo da candidatura doadora; -1 (#NULO numérico, em branco: o doador não é candidato) fica literal por fazer par com a descrição. Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_cargo_candidato_doador` | `DS_CARGO_CANDIDATO_DOADOR` | texto | Cargo da candidatura doadora; #NULO (em branco: o doador não é candidato) fica literal por fazer par com o código. Só na tabela receitas. | — | 2020 a 2026 |
| `numero_partido_doador` | `NR_PARTIDO_DOADOR` | inteiro | Número eleitoral do partido do doador (candidatura ou órgão partidário). O marcador -1 vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `sigla_partido_doador` | `SG_PARTIDO_DOADOR` | texto | Sigla do partido do doador. O marcador #NULO vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `nome_partido_doador` | `NM_PARTIDO_DOADOR` | texto | Nome do partido do doador. O marcador #NULO vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `numero_recibo_doacao` | `NR_RECIBO_DOACAO` | texto | Número do recibo da doação (alfanumérico, até 21 caracteres). O marcador #NULO# vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `numero_documento_doacao` | `NR_DOCUMENTO_DOACAO` | texto | Número do documento da doação, por exemplo o do cheque ou o da transferência (texto livre). O marcador #NULO# vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `sequencial_receita` | `SQ_RECEITA` | texto | Sequencial do lançamento da receita, gerado pelos sistemas eleitorais. O marcador -1 (lançamento sem receita) vira nulo. Só nas tabelas receitas e doador-originario. | — | 2020 a 2026 |
| `data_receita` | `DT_RECEITA` | data | Data da receita declarada. Fica nula nos lançamentos sem receita. Só nas tabelas receitas e doador-originario. | — | 2020 a 2026 |
| `descricao_receita` | `DS_RECEITA` | texto | Descrição resumida da receita, texto livre do prestador de contas. O marcador #NULO vira nulo. Só nas tabelas receitas e doador-originario. | — | 2020 a 2026 |
| `valor_receita` | `VR_RECEITA` | decimal | Valor da receita declarada, em reais, com duas casas decimais. Só nas tabelas receitas e doador-originario. | R$ | 2020 a 2026 |
| `descricao_natureza_recurso_estimavel` | `DS_NATUREZA_RECURSO_ESTIMAVEL` | texto | Natureza do recurso estimável da receita (por exemplo, Publicidade por materiais impressos, Serviços contábeis). O marcador #NULO (receita financeira) vira nulo. Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_genero` | `DS_GENERO` | texto | Gênero autodeclarado da pessoa candidata prestadora de contas (Masculino ou Feminino). Só na tabela receitas. | — | 2020 a 2026 |
| `descricao_cor_raca` | `DS_COR_RACA` | texto | Cor/raça autodeclarada da pessoa candidata prestadora de contas (Branca, Parda, Preta, Amarela, Indígena, Sem Informação). Só na tabela receitas. | — | 2020 a 2026 |
| `cpf_cnpj_doador_originario` | `NR_CPF_CNPJ_DOADOR_ORIGINARIO` | texto | CPF ou CNPJ do doador originário (quem de fato deu o recurso, quando a doação passa por candidatos, partidos ou financiamento coletivo), sem máscara. O marcador -1 vira nulo. Só na tabela doador-originario. | — | 2020 a 2026 |
| `nome_doador_originario` | `NM_DOADOR_ORIGINARIO` | texto | Nome do doador originário declarado à Justiça Eleitoral. O marcador #NULO vira nulo. Só na tabela doador-originario. | — | 2020 a 2026 |
| `nome_doador_originario_rfb` | `NM_DOADOR_ORIGINARIO_RFB` | texto | Nome do doador originário cadastrado na Receita Federal. O marcador #NULO vira nulo. Só na tabela doador-originario. | — | 2020 a 2026 |
| `tipo_doador_originario` | `TP_DOADOR_ORIGINARIO` | texto | Tipo do doador originário quanto à natureza jurídica: F (pessoa física) ou J (pessoa jurídica). O marcador #NULO vira nulo. Só na tabela doador-originario. | — | 2020 a 2026 |
| `codigo_cnae_doador_originario` | `CD_CNAE_DOADOR_ORIGINARIO` | texto | Código CNAE do doador originário pessoa jurídica. A fonte traz -1 em todas as linhas conferidas, que vira nulo. Só na tabela doador-originario. | — | 2020 a 2026 |
| `descricao_cnae_doador_originario` | `DS_CNAE_DOADOR_ORIGINARIO` | texto | Nome da atividade econômica do CNAE do doador originário. A fonte traz #NULO em todas as linhas conferidas, que vira nulo. Só na tabela doador-originario. | — | 2020 a 2026 |
| `codigo_tipo_fornecedor` | `CD_TIPO_FORNECEDOR` | texto | Código do tipo do fornecedor quanto à natureza jurídica (0 pessoa física, 1 pessoa jurídica); -1 é o #NULO numérico da fonte (em branco), mantido literal por fazer par com a descrição. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `descricao_tipo_fornecedor` | `DS_TIPO_FORNECEDOR` | texto | Tipo do fornecedor (PESSOA FÍSICA, PESSOA JURÍDICA); #NULO é o campo em branco da fonte, mantido literal por fazer par com o código. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `codigo_cnae_fornecedor` | `CD_CNAE_FORNECEDOR` | texto | Código CNAE do fornecedor pessoa jurídica (5 dígitos). O marcador -1 vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `descricao_cnae_fornecedor` | `DS_CNAE_FORNECEDOR` | texto | Nome da atividade econômica do CNAE do fornecedor. O marcador #NULO vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `cpf_cnpj_fornecedor` | `NR_CPF_CNPJ_FORNECEDOR` | texto | CPF (11 dígitos) ou CNPJ (14 dígitos) do fornecedor do bem ou serviço da despesa, sem máscara. O marcador -1 vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `nome_fornecedor` | `NM_FORNECEDOR` | texto | Nome do fornecedor declarado à Justiça Eleitoral. O marcador #NULO vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `nome_fornecedor_rfb` | `NM_FORNECEDOR_RFB` | texto | Nome do fornecedor cadastrado na Receita Federal. O marcador #NULO vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `codigo_esfera_partidaria_fornecedor` | `CD_ESFERA_PART_FORNECEDOR` | texto | Código da esfera partidária do fornecedor quando é órgão partidário; -1 é o #NULO numérico da fonte (em branco), mantido literal por fazer par com a descrição. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `descricao_esfera_partidaria_fornecedor` | `DS_ESFERA_PART_FORNECEDOR` | texto | Esfera partidária do fornecedor quando é órgão partidário; #NULO é o campo em branco da fonte, mantido literal por fazer par com o código. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `sigla_uf_fornecedor` | `SG_UF_FORNECEDOR` | texto | Sigla da UF do fornecedor candidato ou órgão partidário. O marcador #NULO# vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `codigo_municipio_tse_fornecedor` | `CD_MUNICIPIO_FORNECEDOR` | texto | Código TSE do município do fornecedor de esfera municipal (não é o código do IBGE). O marcador -1 vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `nome_municipio_fornecedor` | `NM_MUNICIPIO_FORNECEDOR` | texto | Nome do município do fornecedor de esfera municipal. O marcador #NULO vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `sequencial_candidato_fornecedor` | `SQ_CANDIDATO_FORNECEDOR` | texto | Sequencial da candidatura fornecedora, quando o fornecedor é candidato. O marcador -1 vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `numero_candidato_fornecedor` | `NR_CANDIDATO_FORNECEDOR` | inteiro | Número de urna da candidatura fornecedora. O marcador -1 vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `codigo_cargo_fornecedor` | `CD_CARGO_FORNECEDOR` | texto | Código do cargo da candidatura fornecedora; -1 (#NULO numérico, em branco: o fornecedor não é candidato) fica literal por fazer par com a descrição. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `descricao_cargo_fornecedor` | `DS_CARGO_FORNECEDOR` | texto | Cargo da candidatura fornecedora; #NULO (em branco: o fornecedor não é candidato) fica literal por fazer par com o código. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `numero_partido_fornecedor` | `NR_PARTIDO_FORNECEDOR` | inteiro | Número eleitoral do partido do fornecedor (candidatura ou órgão partidário). O marcador -1 vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `sigla_partido_fornecedor` | `SG_PARTIDO_FORNECEDOR` | texto | Sigla do partido do fornecedor. O marcador #NULO vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `nome_partido_fornecedor` | `NM_PARTIDO_FORNECEDOR` | texto | Nome do partido do fornecedor. O marcador #NULO vira nulo. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `descricao_tipo_documento` | `DS_TIPO_DOCUMENTO` | texto | Tipo do documento que comprova a despesa (Nota Fiscal, Recibo, Cupom Fiscal, RPA - Recibo de Pagamento Autônomo, Outro...). O marcador #NULO vira nulo. Só nas tabelas despesas-contratadas e despesas-pagas. | — | 2020 a 2026 |
| `numero_documento` | `NR_DOCUMENTO` | texto | Número do documento que comprova a despesa (alfanumérico, até 50 caracteres, texto livre). Os marcadores #NULO e #NULO# viram nulo. Só nas tabelas despesas-contratadas e despesas-pagas. | — | 2020 a 2026 |
| `codigo_origem_despesa` | `CD_ORIGEM_DESPESA` | texto | Código da origem da despesa, que é o código da conta DRD informado pelo prestador (por exemplo, 20800000 atividades de militância); -1 é o #NULO numérico da fonte (em branco), mantido literal por fazer par com a descrição. Só nas tabelas despesas-contratadas e despesas-pagas. | — | 2020 a 2026 |
| `descricao_origem_despesa` | `DS_ORIGEM_DESPESA` | texto | Origem da despesa conforme o código DRD; #NULO é o campo em branco da fonte, mantido literal por fazer par com o código. Só nas tabelas despesas-contratadas e despesas-pagas. | — | 2020 a 2026 |
| `sequencial_despesa` | `SQ_DESPESA` | texto | Sequencial do lançamento da despesa, gerado pelos sistemas eleitorais. O marcador -1 (lançamento sem despesa) vira nulo. Só nas tabelas despesas-contratadas e despesas-pagas. | — | 2020 a 2026 |
| `data_despesa` | `DT_DESPESA` | data | Data da despesa contratada. Fica nula nos lançamentos sem despesa. Só na tabela despesas-contratadas. | — | 2020 a 2026 |
| `descricao_despesa` | `DS_DESPESA` | texto | Descrição da despesa, texto livre do prestador de contas. O marcador #NULO vira nulo. Só nas tabelas despesas-contratadas e despesas-pagas. | — | 2020 a 2026 |
| `valor_despesa_contratada` | `VR_DESPESA_CONTRATADA` | decimal | Valor da despesa contratada, em reais, com duas casas decimais. Só na tabela despesas-contratadas. | R$ | 2020 a 2026 |
| `codigo_fonte_despesa` | `CD_FONTE_DESPESA` | texto | Código da fonte de recursos da despesa paga (0 fundo partidário, 1 outros recursos, 2 fundo especial de financiamento de campanha). Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `descricao_fonte_despesa` | `DS_FONTE_DESPESA` | texto | Fonte de recursos da despesa paga (Fundo Partidário, Outros Recursos, Fundo Especial de Financiamento de Campanha). Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `codigo_natureza_despesa` | `CD_NATUREZA_DESPESA` | texto | Código da natureza do recurso da despesa paga (1 financeiro). Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `descricao_natureza_despesa` | `DS_NATUREZA_DESPESA` | texto | Natureza do recurso da despesa paga (Financeiro). Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `codigo_especie_recurso` | `CD_ESPECIE_RECURSO` | texto | Código da espécie do recurso usado no pagamento (por exemplo, 19 PIX, 0 cheque, 1 transferência eletrônica, 8 débito em conta). Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `descricao_especie_recurso` | `DS_ESPECIE_RECURSO` | texto | Espécie do recurso usado no pagamento (PIX, Cheque, Transferência eletrônica, Débito em conta, Boleto de cobrança, Em espécie...). Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `sequencial_parcelamento_despesa` | `SQ_PARCELAMENTO_DESPESA` | texto | Sequencial do pagamento (parcela) da despesa, gerado pelos sistemas eleitorais. Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `data_pagamento_despesa` | `DT_PAGTO_DESPESA` | data | Data de pagamento da despesa. Só na tabela despesas-pagas. | — | 2020 a 2026 |
| `valor_pagamento_despesa` | `VR_PAGTO_DESPESA` | decimal | Valor pago da despesa, em reais, com duas casas decimais. Só na tabela despesas-pagas. | R$ | 2020 a 2026 |

## No lake

- Dataset `tse/prestacao-contas`, particionado por `ano`, `tabela` e `uf` (nessa ordem: `ano=2026/tabela=receitas/uf=ac/`), um Parquet por CSV de origem. A ordem põe `tabela` antes de `uf` para que uma tabela de todas as UFs seja um glob simples (`ano=2026/tabela=receitas/*/*.parquet`).
- `ano` e `uf` vêm do nome do membro; `tabela` vem do prefixo dele: `receitas_candidatos` (`receitas`), `receitas_candidatos_doador_originario` (`doador-originario`), `despesas_contratadas_candidatos` (`despesas-contratadas`) e `despesas_pagas_candidatos` (`despesas-pagas`). Prefixo desconhecido não é convertido e vira erro no resultado. O `BR` vai para `uf=br` e o `BRASIL` de uma tabela só é lido se o ZIP não tiver os arquivos por UF dessa mesma tabela (então vai para `uf=__HIVE_DEFAULT_PARTITION__`). A decisão é por tabela: `receitas` e `doador-originario` não se misturam.
- O Parquet é tipado (`quantilica.schema_version` 2), guiado por um contrato de colunas (`contratos/prestacao-contas.columns.toml`, empacotado com o fetcher): nomes por extenso (`VR_RECEITA` vira `valor_receita`, `NR_CPF_CNPJ_DOADOR` vira `cpf_cnpj_doador`), datas `DD/MM/AAAA` como `date`, valores em reais como `decimal(18,2)` (vírgula decimal da fonte), turno, números de urna e de partido como `int32`; códigos, CPF, CNPJ, número de documento e sequenciais ficam texto, com os zeros à esquerda. O contrato é um só para o dataset e reúne as colunas das quatro tabelas (102): o Parquet de cada tabela traz as 102, e as que a tabela não tem ficam nulas (listadas em `quantilica.missing_columns` no rodapé). Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar, e um valor que não converte vira nulo até 0,1% das linhas (`quantilica.cast_nulls` no rodapé). Leitura em Latin-1 com campos entre aspas e quebra de linha; nas amostras o lake tem tantas linhas quanto registros no CSV (3.005, 474, 22.427 e 23.061 nos quatro membros do Acre de 2026).
- O esquema de referência (`prestacao-contas.schema.json`) é um só por dataset: tem 102 colunas, a união das quatro tabelas, e vem do Parquet tipado de uma conversão de amostra (o menor arquivo por UF de cada ano e os `BR` menores). Ele não diz qual coluna é de qual tabela; isso está na descrição de cada coluna do dicionário acima, e a coluna Período diz os anos em que o arquivo de origem tem a coluna. A fonte publica 60 colunas em `receitas`, 23 em `doador-originario`, 53 em `despesas-contratadas` e 28 em `despesas-pagas`.

## Cuidados de uso

- **Dupla contagem (corrigida; lake gerado até a versão 0.3.3 ainda tem).** O ZIP traz um CSV por UF, o `BR` (registros de âmbito nacional, quando existe) e o `BRASIL` (consolidado que repete as UFs e o `BR`). O conversor atual não lê o `BRASIL` quando o ZIP tem os arquivos por UF: lê as UFs (`uf=<sigla>`) e o `BR` (`uf=br`, com `sigla_uf` = `BR`); se o ZIP só tiver o `BRASIL`, ele é lido e vai para `uf=__HIVE_DEFAULT_PARTITION__`. Ao descartar o `BRASIL`, o conversor confere o número de linhas dele com a soma das UFs e do `BR`; se divergir, registra um aviso com as três contagens e mantém só as UFs e o `BR`. Assim somar o lake inteiro conta cada linha uma vez. Um lake gerado antes da correção tem os Parquets do `BRASIL` em `uf=__HIVE_DEFAULT_PARTITION__` e as linhas em dobro: apague `tse/prestacao-contas/` e reconverta (veja o `CHANGELOG.md`). Padrão de nomes conferido no ZIP de 2026: `<família>_2026_<UF>.csv`, `<família>_2026_BR.csv` e `<família>_2026_BRASIL.csv` para cada uma das quatro famílias. A contagem de linhas dos arquivos inteiros não foi conferida; a regra é a mesma dos outros datasets.
- **Quatro tabelas num dataset, separadas pela partição `tabela`.** Receitas, doadores originários, despesas contratadas e despesas pagas têm colunas e significados diferentes. Filtre uma tabela por vez (`tabela=receitas` etc.); com o contrato tipado os Parquets das quatro têm as mesmas 102 colunas, e as que não são da tabela vêm nulas, então ler as quatro juntas não exige mais `union_by_name`, mas mistura conceitos. Somar `valor_receita` com as colunas de despesa mistura conceitos. Até a versão 0.3.3 não havia a partição, e a tabela só se distinguia pelo nome do arquivo ou pela coluna preenchida; o lake antigo precisa ser refeito (veja o `CHANGELOG.md`).
- **Despesa contratada não é despesa paga.** As duas famílias descrevem etapas diferentes do mesmo gasto; não as some.
- **Doador originário.** Cada linha dessa família refere-se a uma receita (`sequencial_receita`) e detalha quem deu o dinheiro originalmente; somar receitas e doadores originários conta a mesma verba duas vezes.
- **Marcadores da fonte.** O LEIAME define `#NULO` (campo em branco), `-1` (em branco nos numéricos) e `-4` (dado pessoal não divulgável); a escrita varia (`#NULO` e `#NULO#`). No lake tipado só o que o LEIAME define como campo em branco (`#NULO`, `#NULO#` e `-1`) vira nulo: em nomes, siglas, CPF/CNPJ do doador e do fornecedor, CNAE, município, sequenciais, números e descrições livres (`descricao_receita`, `descricao_despesa`, `descricao_tipo_documento`). O `-4` do CPF do candidato e do vice (dado pessoal não divulgável) fica literal. Nas colunas de código de domínio fechado e na descrição que as acompanha (fonte, origem e espécie da receita, esfera partidária, tipo de fornecedor, cargo do doador ou fornecedor, origem da despesa) ficam literais (`-1` e `#NULO`), porque são a legenda da fonte.
- **Valores em reais.** `valor_receita`, `valor_despesa_contratada` e `valor_pagamento_despesa` são `decimal(18,2)` e já vêm em reais (a fonte publica `4000,00`, com vírgula decimal e sem separador de milhar); somam sem conversão. Um lançamento sem receita tem `valor_receita` 0,00 e `sequencial_receita` nulo.
- **Datas com erro na fonte.** Cinco datas de pagamento (de 11.257.284) têm ano de um a três dígitos, como `09/09/0006`; viram nulo e a contagem fica em `quantilica.cast_nulls`.
- **Colunas sem descrição.** `codigo_origem_despesa` e `descricao_origem_despesa` existem nas despesas contratadas e pagas, mas o LEIAME das contratadas não as descreve (a descrição na tabela vem do LEIAME das pagas).

## Exemplos

Total de receitas de campanha de 2026 por partido (só a tabela `receitas`, todas as UFs e o `BR`):

```python
import polars as pl

receitas = pl.scan_parquet(
    "lake/tse/prestacao-contas/ano=2026/tabela=receitas/*/*.parquet"
)
resumo = (
    receitas.group_by("sigla_partido")
    .agg(pl.col("valor_receita").sum().alias("receitas_r$"))
    .sort("receitas_r$", descending=True)
    .collect()
)
```

## Referências

- Conjunto de 2024: https://dadosabertos.tse.jus.br/dataset/prestacao-de-contas-eleitorais-2024 (há um por ano)
- Repositório de dados eleitorais (CDN): https://cdn.tse.jus.br/estatistica/sead/odsele/prestacao_contas/
- Layout: `leiame_receitas-candidatos.pdf`, `leiame_receitas-candidatos-doador-originario.pdf`, `leiame_despesas-contratadas-candidatos.pdf` e `leiame_despesas-pagas-candidatos.pdf` dentro de cada ZIP
