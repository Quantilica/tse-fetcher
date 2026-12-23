"""Tests for the typed Parquet of the TSE lake (column contracts)."""

from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from datetime import date, time
from decimal import Decimal
from importlib import resources
from pathlib import Path

import pytest

pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset  # noqa: E402
from quantilica.analytics.lake_nomes import (  # noqa: E402
    chave_de_casamento,
    nome_conforma,
    tipo_logico_de_arrow,
    tipos_logicos_esperados,
)
from quantilica.analytics.schema import DataContract  # noqa: E402

import tse_fetcher.lake as lake_mod  # noqa: E402
from tse_fetcher.lake import (  # noqa: E402
    DECLARED_DATASETS,
    SOURCE_ID,
    contrato,
    converter,
)

DATE = "date32[day]"
TIME = "time64[us]"
DEC2 = "decimal128(18, 2)"

# Cabeçalhos do CSV como o TSE publica (maiúsculas, sem acento).
CABECALHO = {
    "candidatos": (
        "DT_GERACAO HH_GERACAO ANO_ELEICAO CD_TIPO_ELEICAO NM_TIPO_ELEICAO NR_TURNO "
        "CD_ELEICAO DS_ELEICAO DT_ELEICAO TP_ABRANGENCIA SG_UF SG_UE NM_UE CD_CARGO "
        "DS_CARGO SQ_CANDIDATO NR_CANDIDATO NM_CANDIDATO NM_URNA_CANDIDATO "
        "NM_SOCIAL_CANDIDATO NR_CPF_CANDIDATO NR_CNPJ_CANDIDATO DS_EMAIL "
        "CD_SITUACAO_CANDIDATURA DS_SITUACAO_CANDIDATURA TP_AGREMIACAO NR_PARTIDO "
        "SG_PARTIDO NM_PARTIDO NR_FEDERACAO NM_FEDERACAO SG_FEDERACAO "
        "DS_COMPOSICAO_FEDERACAO SQ_COLIGACAO NM_COLIGACAO DS_COMPOSICAO_COLIGACAO "
        "SG_UF_NASCIMENTO DT_NASCIMENTO NR_TITULO_ELEITORAL_CANDIDATO CD_GENERO "
        "DS_GENERO CD_GRAU_INSTRUCAO DS_GRAU_INSTRUCAO CD_ESTADO_CIVIL "
        "DS_ESTADO_CIVIL CD_COR_RACA DS_COR_RACA CD_OCUPACAO DS_OCUPACAO "
        "CD_SIT_TOT_TURNO DS_SIT_TOT_TURNO"
    ).split(),
    "bens-candidatos": (
        "DT_GERACAO HH_GERACAO ANO_ELEICAO CD_TIPO_ELEICAO NM_TIPO_ELEICAO "
        "CD_ELEICAO DS_ELEICAO DT_ELEICAO SG_UF SG_UE NM_UE SQ_CANDIDATO "
        "NR_ORDEM_BEM_CANDIDATO CD_TIPO_BEM_CANDIDATO DS_TIPO_BEM_CANDIDATO "
        "DS_BEM_CANDIDATO VR_BEM_CANDIDATO DT_ULT_ATUAL_BEM_CANDIDATO "
        "HH_ULT_ATUAL_BEM_CANDIDATO"
    ).split(),
    "votacao-munzona": (
        "DT_GERACAO HH_GERACAO ANO_ELEICAO CD_TIPO_ELEICAO NM_TIPO_ELEICAO NR_TURNO "
        "CD_ELEICAO DS_ELEICAO DT_ELEICAO TP_ABRANGENCIA SG_UF SG_UE NM_UE "
        "CD_MUNICIPIO NM_MUNICIPIO NR_ZONA CD_CARGO DS_CARGO SQ_CANDIDATO "
        "NR_CANDIDATO NM_CANDIDATO NM_URNA_CANDIDATO NM_SOCIAL_CANDIDATO "
        "CD_SITUACAO_CANDIDATURA DS_SITUACAO_CANDIDATURA CD_DETALHE_SITUACAO_CAND "
        "DS_DETALHE_SITUACAO_CAND CD_SITUACAO_JULGAMENTO DS_SITUACAO_JULGAMENTO "
        "CD_SITUACAO_CASSACAO DS_SITUACAO_CASSACAO CD_SITUACAO_DCONST_DIPLOMA "
        "DS_SITUACAO_DCONST_DIPLOMA TP_AGREMIACAO NR_PARTIDO SG_PARTIDO NM_PARTIDO "
        "NR_FEDERACAO NM_FEDERACAO SG_FEDERACAO DS_COMPOSICAO_FEDERACAO "
        "SQ_COLIGACAO NM_COLIGACAO DS_COMPOSICAO_COLIGACAO ST_VOTO_EM_TRANSITO "
        "QT_VOTOS_NOMINAIS NM_TIPO_DESTINACAO_VOTOS QT_VOTOS_NOMINAIS_VALIDOS "
        "CD_SIT_TOT_TURNO DS_SIT_TOT_TURNO"
    ).split(),
}
_PRESTACAO_COMUM = (
    "DT_GERACAO HH_GERACAO AA_ELEICAO CD_TIPO_ELEICAO NM_TIPO_ELEICAO CD_ELEICAO "
    "DS_ELEICAO DT_ELEICAO ST_TURNO TP_PRESTACAO_CONTAS DT_PRESTACAO_CONTAS "
    "SQ_PRESTADOR_CONTAS SG_UF"
)
_PRESTACAO_CANDIDATURA = (
    "SG_UE NM_UE NR_CNPJ_PRESTADOR_CONTA CD_CARGO DS_CARGO SQ_CANDIDATO "
    "NR_CANDIDATO NM_CANDIDATO NR_CPF_CANDIDATO NR_CPF_VICE_CANDIDATO NR_PARTIDO "
    "SG_PARTIDO NM_PARTIDO"
)
CABECALHO_PRESTACAO = {
    "receitas": (
        f"{_PRESTACAO_COMUM} {_PRESTACAO_CANDIDATURA} CD_FONTE_RECEITA "
        "DS_FONTE_RECEITA CD_ORIGEM_RECEITA DS_ORIGEM_RECEITA CD_NATUREZA_RECEITA "
        "DS_NATUREZA_RECEITA CD_ESPECIE_RECEITA DS_ESPECIE_RECEITA CD_CNAE_DOADOR "
        "DS_CNAE_DOADOR NR_CPF_CNPJ_DOADOR NM_DOADOR NM_DOADOR_RFB "
        "CD_ESFERA_PARTIDARIA_DOADOR DS_ESFERA_PARTIDARIA_DOADOR SG_UF_DOADOR "
        "CD_MUNICIPIO_DOADOR NM_MUNICIPIO_DOADOR SQ_CANDIDATO_DOADOR "
        "NR_CANDIDATO_DOADOR CD_CARGO_CANDIDATO_DOADOR DS_CARGO_CANDIDATO_DOADOR "
        "NR_PARTIDO_DOADOR SG_PARTIDO_DOADOR NM_PARTIDO_DOADOR NR_RECIBO_DOACAO "
        "NR_DOCUMENTO_DOACAO SQ_RECEITA DT_RECEITA DS_RECEITA VR_RECEITA "
        "DS_NATUREZA_RECURSO_ESTIMAVEL DS_GENERO DS_COR_RACA"
    ).split(),
    "doador-originario": (
        f"{_PRESTACAO_COMUM} NR_CPF_CNPJ_DOADOR_ORIGINARIO NM_DOADOR_ORIGINARIO "
        "NM_DOADOR_ORIGINARIO_RFB TP_DOADOR_ORIGINARIO CD_CNAE_DOADOR_ORIGINARIO "
        "DS_CNAE_DOADOR_ORIGINARIO SQ_RECEITA DT_RECEITA DS_RECEITA VR_RECEITA"
    ).split(),
    "despesas-contratadas": (
        f"{_PRESTACAO_COMUM} {_PRESTACAO_CANDIDATURA} CD_TIPO_FORNECEDOR "
        "DS_TIPO_FORNECEDOR CD_CNAE_FORNECEDOR DS_CNAE_FORNECEDOR "
        "NR_CPF_CNPJ_FORNECEDOR NM_FORNECEDOR NM_FORNECEDOR_RFB "
        "CD_ESFERA_PART_FORNECEDOR DS_ESFERA_PART_FORNECEDOR SG_UF_FORNECEDOR "
        "CD_MUNICIPIO_FORNECEDOR NM_MUNICIPIO_FORNECEDOR SQ_CANDIDATO_FORNECEDOR "
        "NR_CANDIDATO_FORNECEDOR CD_CARGO_FORNECEDOR DS_CARGO_FORNECEDOR "
        "NR_PARTIDO_FORNECEDOR SG_PARTIDO_FORNECEDOR NM_PARTIDO_FORNECEDOR "
        "DS_TIPO_DOCUMENTO NR_DOCUMENTO CD_ORIGEM_DESPESA DS_ORIGEM_DESPESA "
        "SQ_DESPESA DT_DESPESA DS_DESPESA VR_DESPESA_CONTRATADA"
    ).split(),
    "despesas-pagas": (
        f"{_PRESTACAO_COMUM} DS_TIPO_DOCUMENTO NR_DOCUMENTO CD_FONTE_DESPESA "
        "DS_FONTE_DESPESA CD_ORIGEM_DESPESA DS_ORIGEM_DESPESA CD_NATUREZA_DESPESA "
        "DS_NATUREZA_DESPESA CD_ESPECIE_RECURSO DS_ESPECIE_RECURSO SQ_DESPESA "
        "SQ_PARCELAMENTO_DESPESA DT_PAGTO_DESPESA DS_DESPESA VR_PAGTO_DESPESA"
    ).split(),
}

# Valor típico de cada coluna da fonte, como o CSV traz (tudo entre aspas).
TIPICO = {
    "DT_GERACAO": "15/12/2026",
    "HH_GERACAO": "03:16:25",
    "ANO_ELEICAO": "2022",
    "AA_ELEICAO": "2022",
    "CD_TIPO_ELEICAO": "2",
    "NM_TIPO_ELEICAO": "ELEIÇÃO ORDINÁRIA",
    "NR_TURNO": "1",
    "ST_TURNO": "1",
    "CD_ELEICAO": "546",
    "DS_ELEICAO": "Eleições Gerais Estaduais 2022",
    "DT_ELEICAO": "02/10/2022",
    "TP_ABRANGENCIA": "ESTADUAL",
    "SG_UF": "SP",
    "SG_UE": "SP",
    "NM_UE": "SÃO PAULO",
    "CD_CARGO": "7",
    "DS_CARGO": "DEPUTADO ESTADUAL",
    "SQ_CANDIDATO": "250001234567",
    "NR_CANDIDATO": "13123",
    "NM_CANDIDATO": "MARIA DA SILVA",
    "NM_URNA_CANDIDATO": "MARIA",
    "NM_SOCIAL_CANDIDATO": "#NULO#",
    "NR_CPF_CANDIDATO": "00123456789",
    "NR_CNPJ_CANDIDATO": "#NULO",
    "DS_EMAIL": "NÃO DIVULGÁVEL",
    "CD_SITUACAO_CANDIDATURA": "12",
    "DS_SITUACAO_CANDIDATURA": "APTO",
    "TP_AGREMIACAO": "PARTIDO ISOLADO",
    "NR_PARTIDO": "13",
    "SG_PARTIDO": "PT",
    "NM_PARTIDO": "PARTIDO DOS TRABALHADORES",
    "NR_FEDERACAO": "-1",
    "NM_FEDERACAO": "#NULO#",
    "SG_FEDERACAO": "#NULO#",
    "DS_COMPOSICAO_FEDERACAO": "#NULO#",
    "SQ_COLIGACAO": "250000123456",
    "NM_COLIGACAO": "PARTIDO ISOLADO",
    "DS_COMPOSICAO_COLIGACAO": "PT",
    "SG_UF_NASCIMENTO": "SP",
    "DT_NASCIMENTO": "25/09/1972",
    "NR_TITULO_ELEITORAL_CANDIDATO": "012206781040",
    "CD_GENERO": "4",
    "DS_GENERO": "FEMININO",
    "CD_GRAU_INSTRUCAO": "8",
    "DS_GRAU_INSTRUCAO": "SUPERIOR COMPLETO",
    "CD_ESTADO_CIVIL": "3",
    "DS_ESTADO_CIVIL": "CASADO(A)",
    "CD_COR_RACA": "01",
    "DS_COR_RACA": "BRANCA",
    "CD_OCUPACAO": "257",
    "DS_OCUPACAO": "SERVIDOR PÚBLICO MUNICIPAL",
    "CD_SIT_TOT_TURNO": "-1",
    "DS_SIT_TOT_TURNO": "#NULO",
    # bens
    "NR_ORDEM_BEM_CANDIDATO": "1",
    "CD_TIPO_BEM_CANDIDATO": "21",
    "DS_TIPO_BEM_CANDIDATO": "Veículo automotor terrestre: caminhão, automóvel, moto",
    "DS_BEM_CANDIDATO": "CARRO GOL 2010",
    "VR_BEM_CANDIDATO": "20000,50",
    "DT_ULT_ATUAL_BEM_CANDIDATO": "07/07/2026",
    "HH_ULT_ATUAL_BEM_CANDIDATO": "00:53:49",
    # votação
    "CD_MUNICIPIO": "71072",
    "NM_MUNICIPIO": "SÃO PAULO",
    "NR_ZONA": "1",
    "CD_DETALHE_SITUACAO_CAND": "-3",
    "DS_DETALHE_SITUACAO_CAND": "#NE",
    "CD_SITUACAO_JULGAMENTO": "2",
    "DS_SITUACAO_JULGAMENTO": "DEFERIDO",
    "CD_SITUACAO_CASSACAO": "-1",
    "DS_SITUACAO_CASSACAO": "#NULO",
    "CD_SITUACAO_DCONST_DIPLOMA": "-3",
    "DS_SITUACAO_DCONST_DIPLOMA": "#NE",
    "CD_SITUACAO_DIPLOMA": "-3",
    "DS_SITUACAO_DIPLOMA": "#NE",
    "ST_VOTO_EM_TRANSITO": "N",
    "QT_VOTOS_NOMINAIS": "1234",
    "NM_TIPO_DESTINACAO_VOTOS": "Válido",
    "QT_VOTOS_NOMINAIS_VALIDOS": "1234",
    # prestação de contas
    "TP_PRESTACAO_CONTAS": "Final",
    "DT_PRESTACAO_CONTAS": "05/11/2022",
    "SQ_PRESTADOR_CONTAS": "0123456789",
    "NR_CNPJ_PRESTADOR_CONTA": "00012345000199",
    "NR_CPF_VICE_CANDIDATO": "-4",
    "CD_FONTE_RECEITA": "1",
    "DS_FONTE_RECEITA": "OUTROS RECURSOS",
    "CD_ORIGEM_RECEITA": "10010200",
    "DS_ORIGEM_RECEITA": "Recursos de pessoas físicas",
    "CD_NATUREZA_RECEITA": "1",
    "DS_NATUREZA_RECEITA": "FINANCEIRO",
    "CD_ESPECIE_RECEITA": "19",
    "DS_ESPECIE_RECEITA": "PIX",
    "CD_CNAE_DOADOR": "-1",
    "DS_CNAE_DOADOR": "#NULO",
    "NR_CPF_CNPJ_DOADOR": "01234567890",
    "NM_DOADOR": "JOÃO DOADOR",
    "NM_DOADOR_RFB": "JOAO DOADOR",
    "CD_ESFERA_PARTIDARIA_DOADOR": "-1",
    "DS_ESFERA_PARTIDARIA_DOADOR": "#NULO",
    "SG_UF_DOADOR": "#NULO#",
    "CD_MUNICIPIO_DOADOR": "-1",
    "NM_MUNICIPIO_DOADOR": "#NULO",
    "SQ_CANDIDATO_DOADOR": "-1",
    "NR_CANDIDATO_DOADOR": "-1",
    "CD_CARGO_CANDIDATO_DOADOR": "-1",
    "DS_CARGO_CANDIDATO_DOADOR": "#NULO",
    "NR_PARTIDO_DOADOR": "-1",
    "SG_PARTIDO_DOADOR": "#NULO",
    "NM_PARTIDO_DOADOR": "#NULO",
    "NR_RECIBO_DOACAO": "000111165951SP000001E",
    "NR_DOCUMENTO_DOACAO": "#NULO#",
    "SQ_RECEITA": "48669360",
    "DT_RECEITA": "12/09/2022",
    "DS_RECEITA": "#NULO",
    "VR_RECEITA": "1500,25",
    "DS_NATUREZA_RECURSO_ESTIMAVEL": "#NULO",
    "DS_GENERO_PRESTADOR": "Feminino",
    "DS_COR_RACA_PRESTADOR": "Parda",
    "NR_CPF_CNPJ_DOADOR_ORIGINARIO": "-1",
    "NM_DOADOR_ORIGINARIO": "#NULO",
    "NM_DOADOR_ORIGINARIO_RFB": "#NULO",
    "TP_DOADOR_ORIGINARIO": "#NULO",
    "CD_CNAE_DOADOR_ORIGINARIO": "-1",
    "DS_CNAE_DOADOR_ORIGINARIO": "#NULO",
    "CD_TIPO_FORNECEDOR": "1",
    "DS_TIPO_FORNECEDOR": "PESSOA JURÍDICA",
    "CD_CNAE_FORNECEDOR": "18130",
    "DS_CNAE_FORNECEDOR": "Impressão de materiais para outros usos",
    "NR_CPF_CNPJ_FORNECEDOR": "13347016000117",
    "NM_FORNECEDOR": "GRÁFICA LTDA",
    "NM_FORNECEDOR_RFB": "GRAFICA LTDA",
    "CD_ESFERA_PART_FORNECEDOR": "-1",
    "DS_ESFERA_PART_FORNECEDOR": "#NULO",
    "SG_UF_FORNECEDOR": "#NULO#",
    "CD_MUNICIPIO_FORNECEDOR": "-1",
    "NM_MUNICIPIO_FORNECEDOR": "#NULO",
    "SQ_CANDIDATO_FORNECEDOR": "-1",
    "NR_CANDIDATO_FORNECEDOR": "-1",
    "CD_CARGO_FORNECEDOR": "-1",
    "DS_CARGO_FORNECEDOR": "#NULO",
    "NR_PARTIDO_FORNECEDOR": "-1",
    "SG_PARTIDO_FORNECEDOR": "#NULO",
    "NM_PARTIDO_FORNECEDOR": "#NULO",
    "DS_TIPO_DOCUMENTO": "Nota Fiscal",
    "NR_DOCUMENTO": "0001234",
    "CD_ORIGEM_DESPESA": "20140000",
    "DS_ORIGEM_DESPESA": "Publicidade por materiais impressos",
    "SQ_DESPESA": "50663769",
    "DT_DESPESA": "09/09/2022",
    "DS_DESPESA": "SANTINHOS",
    "VR_DESPESA_CONTRATADA": "800,00",
    "CD_FONTE_DESPESA": "2",
    "DS_FONTE_DESPESA": "Fundo Especial de Financiamento de Campanha",
    "CD_NATUREZA_DESPESA": "1",
    "DS_NATUREZA_DESPESA": "Financeiro",
    "CD_ESPECIE_RECURSO": "19",
    "DS_ESPECIE_RECURSO": "PIX",
    "SQ_PARCELAMENTO_DESPESA": "61675742",
    "DT_PAGTO_DESPESA": "13/09/2022",
    "VR_PAGTO_DESPESA": "500,00",
}


@dataclass(frozen=True)
class Case:
    """A synthetic raw CSV that mirrors the real one, and the Parquet it must give."""

    dataset_id: str
    tabela: str | None
    zip_name: str
    member: str
    typed: dict[str, str]
    first_row: dict[str, object]
    override: dict[str, str]

    @property
    def header(self) -> list[str]:
        if self.tabela is None:
            return CABECALHO[self.dataset_id]
        return CABECALHO_PRESTACAO[self.tabela]

    @property
    def id(self) -> str:
        return self.tabela or self.dataset_id


def _valor(coluna: str, tabela: str | None) -> str:
    if tabela == "receitas" and coluna in ("DS_GENERO", "DS_COR_RACA"):
        return TIPICO[f"{coluna}_PRESTADOR"]
    return TIPICO.get(coluna, "x")


CASES = (
    Case(
        dataset_id="candidatos",
        tabela=None,
        zip_name="consulta_cand_2022.zip",
        member="consulta_cand_2022_SP.csv",
        typed={
            "data_geracao": DATE,
            "hora_geracao": TIME,
            "ano_eleicao": "int32",
            "numero_turno": "int32",
            "data_eleicao": DATE,
            "numero_candidato": "int32",
            "numero_partido": "int32",
            "numero_federacao": "int32",
            "data_nascimento": DATE,
        },
        override={},
        first_row={
            "data_geracao": date(2026, 12, 15),
            "hora_geracao": time(3, 16, 25),
            "ano_eleicao": 2022,
            "numero_turno": 1,
            "data_eleicao": date(2022, 10, 2),
            "numero_candidato": 13123,
            "numero_partido": 13,
            "cpf_candidato": "00123456789",
            "numero_titulo_eleitoral_candidato": "012206781040",
            "data_nascimento": date(1972, 9, 25),
            "codigo_cor_raca": "01",
            "email_candidato": "NÃO DIVULGÁVEL",
        },
    ),
    Case(
        dataset_id="bens-candidatos",
        tabela=None,
        zip_name="bem_candidato_2022.zip",
        member="bem_candidato_2022_SP.csv",
        typed={
            "data_geracao": DATE,
            "hora_geracao": TIME,
            "ano_eleicao": "int32",
            "data_eleicao": DATE,
            "numero_ordem_bem": "int32",
            "valor_bem": DEC2,
            "data_ultima_atualizacao_bem": DATE,
            "hora_ultima_atualizacao_bem": TIME,
        },
        override={},
        first_row={
            "numero_ordem_bem": 1,
            "valor_bem": Decimal("20000.50"),
            "data_ultima_atualizacao_bem": date(2026, 7, 7),
            "hora_ultima_atualizacao_bem": time(0, 53, 49),
            "sequencial_candidato": "250001234567",
        },
    ),
    Case(
        dataset_id="votacao-munzona",
        tabela=None,
        zip_name="votacao_candidato_munzona_2022.zip",
        member="votacao_candidato_munzona_2022_SP.csv",
        typed={
            "data_geracao": DATE,
            "hora_geracao": TIME,
            "ano_eleicao": "int32",
            "numero_turno": "int32",
            "data_eleicao": DATE,
            "numero_zona": "int32",
            "numero_candidato": "int32",
            "numero_partido": "int32",
            "numero_federacao": "int32",
            "voto_em_transito": "bool",
            "quantidade_votos_nominais": "int32",
            "quantidade_votos_nominais_validos": "int32",
        },
        override={},
        first_row={
            "codigo_municipio_tse": "71072",
            "numero_zona": 1,
            "voto_em_transito": False,
            "quantidade_votos_nominais": 1234,
            "quantidade_votos_nominais_validos": 1234,
        },
    ),
    Case(
        dataset_id="prestacao-contas",
        tabela="receitas",
        zip_name="prestacao_de_contas_eleitorais_candidatos_2022.zip",
        member="receitas_candidatos_2022_SP.csv",
        typed={
            "data_geracao": DATE,
            "hora_geracao": TIME,
            "ano_eleicao": "int32",
            "data_eleicao": DATE,
            "numero_ultimo_turno": "int32",
            "data_prestacao_contas": DATE,
            "numero_candidato": "int32",
            "numero_partido": "int32",
            "numero_candidato_doador": "int32",
            "numero_partido_doador": "int32",
            "data_receita": DATE,
            "valor_receita": DEC2,
            "numero_candidato_fornecedor": "int32",
            "numero_partido_fornecedor": "int32",
            "data_despesa": DATE,
            "valor_despesa_contratada": DEC2,
            "data_pagamento_despesa": DATE,
            "valor_pagamento_despesa": DEC2,
        },
        override={},
        first_row={
            "sequencial_prestador_contas": "0123456789",
            "cnpj_prestador_conta": "00012345000199",
            "cpf_candidato": "00123456789",
            "data_receita": date(2022, 9, 12),
            "valor_receita": Decimal("1500.25"),
            "descricao_genero": "Feminino",
        },
    ),
    Case(
        dataset_id="prestacao-contas",
        tabela="doador-originario",
        zip_name="prestacao_de_contas_eleitorais_candidatos_2022.zip",
        member="receitas_candidatos_doador_originario_2022_SP.csv",
        typed={},
        override={},
        first_row={
            "sequencial_receita": "48669360",
            "valor_receita": Decimal("1500.25"),
        },
    ),
    Case(
        dataset_id="prestacao-contas",
        tabela="despesas-contratadas",
        zip_name="prestacao_de_contas_eleitorais_candidatos_2022.zip",
        member="despesas_contratadas_candidatos_2022_SP.csv",
        typed={},
        override={},
        first_row={
            "cpf_cnpj_fornecedor": "13347016000117",
            "data_despesa": date(2022, 9, 9),
            "valor_despesa_contratada": Decimal("800.00"),
            "numero_documento": "0001234",
        },
    ),
    Case(
        dataset_id="prestacao-contas",
        tabela="despesas-pagas",
        zip_name="prestacao_de_contas_eleitorais_candidatos_2022.zip",
        member="despesas_pagas_candidatos_2022_SP.csv",
        typed={},
        override={},
        first_row={
            "sequencial_parcelamento_despesa": "61675742",
            "data_pagamento_despesa": date(2022, 9, 13),
            "valor_pagamento_despesa": Decimal("500.00"),
        },
    ),
)
CASE_IDS = [c.id for c in CASES]
# Tipos de uma coluna que não é texto, por dataset (as demais são ``string``).
TIPADAS = {
    "candidatos": CASES[0].typed,
    "bens-candidatos": CASES[1].typed,
    "votacao-munzona": CASES[2].typed,
    "prestacao-contas": CASES[3].typed,
}


def _csv(header: list[str], rows: list[dict[str, str]], tabela: str | None) -> bytes:
    linhas = [";".join(f'"{h}"' for h in header)]
    for over in rows:
        valores = {h: over.get(h, _valor(h.upper(), tabela)) for h in header}
        linhas.append(
            ";".join('"' + v.replace('"', '""') + '"' for v in valores.values())
        )
    return ("\n".join(linhas) + "\n").encode("latin-1")


def _write_raw(
    root: Path,
    case: Case,
    *,
    rows: list[dict[str, str]] | None = None,
    header: list[str] | None = None,
) -> Path:
    path = root / case.dataset_id / case.zip_name
    path.parent.mkdir(parents=True, exist_ok=True)
    corpo = _csv(header or case.header, rows or [{}, {}], case.tabela)
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(case.member, corpo)
    return path


def _parquets(lake: Path, dataset_id: str) -> list[Path]:
    return sorted((lake / SOURCE_ID / dataset_id).rglob("*.parquet"))


def _convert(tmp_path: Path, case: Case, **kw):
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _write_raw(raw, case, **kw)
    result = converter.convert(raw, lake, datasets=[case.dataset_id])
    return result, lake


def _parquet_da_tabela(lake: Path, case: Case) -> Path:
    arquivos = _parquets(lake, case.dataset_id)
    if case.tabela is not None:
        arquivos = [p for p in arquivos if f"tabela={case.tabela}" in p.parts]
    (arquivo,) = arquivos
    return arquivo


def _nomes_do_cabecalho(case: Case, header: list[str]) -> list[str]:
    """Colunas do contrato que o cabeçalho traz, na ordem do contrato.

    As que o cabeçalho não traz (de outra tabela ou de outra era) não são gravadas:
    ficam só em ``quantilica.missing_columns``.
    """
    chaves = {chave_de_casamento(h) for h in header}
    return [
        f.name
        for f in contrato(case.dataset_id).fields
        if any(chave_de_casamento(n) in chaves for n in f.nome_na_fonte)
    ]


# --- contracts packaged with the fetcher ----------------------------------------------


def test_cases_cover_every_declared_dataset_and_table() -> None:
    assert {c.dataset_id for c in CASES} == set(DECLARED_DATASETS)
    assert {c.tabela for c in CASES if c.dataset_id == "prestacao-contas"} == {
        "receitas",
        "doador-originario",
        "despesas-contratadas",
        "despesas-pagas",
    }
    assert set(converter.datasets()) == set(DECLARED_DATASETS)


@pytest.mark.parametrize("dataset_id", DECLARED_DATASETS)
def test_contract_is_packaged_and_found_by_importlib_resources(
    dataset_id: str,
) -> None:
    resource = (
        resources.files("tse_fetcher") / "contratos" / f"{dataset_id}.columns.toml"
    )
    assert resource.is_file()

    contract = contrato(dataset_id)

    assert isinstance(contract, DataContract)
    assert contract.dataset_id == dataset_id
    assert contract.version == 2
    assert contract.conformado
    assert contract.colunas_extras == "erro"
    assert contrato(dataset_id) is contract  # cached


def test_every_packaged_contract_belongs_to_a_declared_dataset() -> None:
    folder = resources.files("tse_fetcher") / "contratos"
    names = {
        item.name.removesuffix(".columns.toml")
        for item in folder.iterdir()
        if item.name.endswith(".columns.toml")
    }
    assert names == set(converter.datasets())


def test_missing_contract_is_an_error() -> None:
    with pytest.raises(FileNotFoundError, match="nao-existe"):
        contrato("nao-existe")


@pytest.mark.parametrize("dataset_id", DECLARED_DATASETS)
def test_contract_definition_names_and_descriptions(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    contract.check_definition()
    for f in contract.fields:
        assert f.description, f"{dataset_id}.{f.name} sem descricao"
        assert f.nome_na_fonte, f"{dataset_id}.{f.name} sem nome_na_fonte"
        assert nome_conforma(f.name), f"{dataset_id}.{f.name} fora do padrão"
        assert not f.name.startswith(("cd_", "nm_", "ds_", "nr_", "dt_", "vr_", "sg_"))
        # A descrição vai para os docs: frase com ponto final.
        assert f.description.rstrip().endswith("."), f"{dataset_id}.{f.name}"
        if f.tipo and f.tipo.startswith("decimal"):
            assert f.unidade == "R$", f"{dataset_id}.{f.name}"
        if f.tipo and f.tipo.startswith(("decimal", "float", "int")):
            assert f.separador_decimal == ",", f"{dataset_id}.{f.name}"


@pytest.mark.parametrize("dataset_id", DECLARED_DATASETS)
def test_contract_survives_a_toml_round_trip(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    again = DataContract.from_toml(contract.to_toml())

    assert again.sha256() == contract.sha256()
    assert [f.name for f in again.fields] == [f.name for f in contract.fields]


def test_contract_names_are_unique_and_cover_the_source_headers() -> None:
    for dataset_id in DECLARED_DATASETS:
        nomes = [f.name for f in contrato(dataset_id).fields]
        assert len(nomes) == len(set(nomes)), dataset_id
    # Toda coluna do cabeçalho real de cada tabela está no contrato do dataset.
    for case in CASES:
        declaradas = {
            chave_de_casamento(n)
            for f in contrato(case.dataset_id).fields
            for n in f.nome_na_fonte
        }
        for coluna in case.header:
            assert chave_de_casamento(coluna) in declaradas


# --- one conversion per dataset (and per table) ---------------------------------------


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_is_converted_with_names_and_types_of_the_contract(
    case: Case, tmp_path: Path
) -> None:
    result, lake = _convert(tmp_path, case)

    assert (result.converted, result.skipped, result.errors) == (1, 0, [])
    schema = pq.read_schema(_parquet_da_tabela(lake, case))
    # Ordem das colunas = ordem do contrato; as que a tabela não tem não são gravadas.
    assert schema.names == _nomes_do_cabecalho(case, case.header)
    esperado = TIPADAS[case.dataset_id]
    for f in schema:
        assert str(f.type) == esperado.get(f.name, "string"), f.name
        assert not pa.types.is_large_string(f.type), f.name
        assert not pa.types.is_null(f.type), f.name
        assert not pa.types.is_dictionary(f.type), f.name
        expected = tipos_logicos_esperados(f.name)
        if expected is not None:
            assert tipo_logico_de_arrow(str(f.type)) in expected, f.name
    assert check_dataset(lake / SOURCE_ID / case.dataset_id) == []


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_values_are_parsed(case: Case, tmp_path: Path) -> None:
    _, lake = _convert(tmp_path, case)

    table = pq.read_table(_parquet_da_tabela(lake, case))
    assert table.num_rows == 2
    first = {name: table.column(name)[0].as_py() for name in table.schema.names}
    for name, expected in case.first_row.items():
        assert first[name] == expected, name


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_footer_records_schema_contract_and_converter(
    case: Case, tmp_path: Path
) -> None:
    _, lake = _convert(tmp_path, case)

    meta = {
        k.decode(): v.decode()
        for k, v in (
            pq.read_schema(_parquet_da_tabela(lake, case)).metadata or {}
        ).items()
    }
    contract = contrato(case.dataset_id)
    assert meta["quantilica.schema_version"] == "2"
    assert meta["quantilica.contract.version"] == "2"
    assert meta["quantilica.contract.id"] == case.dataset_id
    assert meta["quantilica.source_id"] == SOURCE_ID
    assert meta["quantilica.dataset_id"] == case.dataset_id
    assert meta["quantilica.contract.sha256"] == contract.sha256()
    assert meta["quantilica.converter"] == lake_mod._zip_converter_tag(contract)
    assert "quantilica.cast_nulls" not in meta or not json.loads(
        meta["quantilica.cast_nulls"]
    )
    faltam = set(json.loads(meta.get("quantilica.missing_columns", "[]")))
    das_tabela = {chave_de_casamento(c) for c in case.header}
    for f in contract.fields:
        presente = any(chave_de_casamento(n) in das_tabela for n in f.nome_na_fonte)
        assert (f.name in faltam) == (not presente), f.name
    descriptor = json.loads(
        (lake / SOURCE_ID / case.dataset_id / "_dataset.json").read_text()
    )
    assert descriptor["schema_version"] == 2
    assert descriptor["contract_version"] == 2
    assert descriptor["dataset_id"] == case.dataset_id


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_raw_header_in_lower_case_still_matches(case: Case, tmp_path: Path) -> None:
    header = [h.lower() for h in case.header]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    path = raw / case.dataset_id / case.zip_name
    path.parent.mkdir(parents=True)
    corpo = _csv(header, [{}, {}], case.tabela)
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(case.member, corpo)

    result = converter.convert(raw, lake, datasets=[case.dataset_id])

    assert result.errors == []
    assert pq.read_schema(_parquet_da_tabela(lake, case)).names == (
        _nomes_do_cabecalho(case, case.header)
    )


# --- markers, legends and leading zeros -----------------------------------------------


def test_absence_markers_become_null_and_legends_stay(tmp_path: Path) -> None:
    case = CASES[0]
    # NM_SOCIAL_CANDIDATO #NULO#, NR_FEDERACAO -1 e CNPJ #NULO viram nulo;
    # CD_SIT_TOT_TURNO -1 / DS_SIT_TOT_TURNO #NULO são legenda e ficam literais.
    result, lake = _convert(tmp_path, case)

    assert result.errors == []
    row = pq.read_table(_parquet_da_tabela(lake, case)).to_pylist()[0]
    assert row["nome_social_candidato"] is None
    assert row["numero_federacao"] is None
    assert row["nome_federacao"] is None
    assert row["cnpj_candidato"] is None
    assert row["codigo_situacao_totalizacao_turno"] == "-1"
    assert row["descricao_situacao_totalizacao_turno"] == "#NULO"
    assert row["descricao_situacao_candidatura"] == "APTO"


def test_hidden_personal_data_markers(tmp_path: Path) -> None:
    case = CASES[0]
    oculto = {
        "NR_CPF_CANDIDATO": "-4",
        "NR_TITULO_ELEITORAL_CANDIDATO": "-4",
        "DT_NASCIMENTO": "",
        "NM_SOCIAL_CANDIDATO": "NÃO DIVULGÁVEL",
        "CD_GENERO": "-4",
        "DS_GENERO": "NÃO DIVULGÁVEL",
        "SG_UF_NASCIMENTO": "Não divulgável",
    }

    result, lake = _convert(tmp_path, case, rows=[oculto, {}])

    assert result.errors == []
    rows = pq.read_table(_parquet_da_tabela(lake, case)).to_pylist()
    # -4 é "dado pessoal não divulgável" (LEIAME), distinto de vazio: fica literal.
    assert rows[0]["cpf_candidato"] == "-4"
    assert rows[0]["numero_titulo_eleitoral_candidato"] == "-4"
    assert rows[0]["data_nascimento"] is None
    # No texto e na legenda, o marcador de sigilo fica como a fonte publica.
    assert rows[0]["nome_social_candidato"] == "NÃO DIVULGÁVEL"
    assert (rows[0]["codigo_genero"], rows[0]["descricao_genero"]) == (
        "-4",
        "NÃO DIVULGÁVEL",
    )
    assert rows[0]["sigla_uf_nascimento"] == "Não divulgável"
    assert rows[1]["cpf_candidato"] == "00123456789"


def test_identifiers_keep_leading_zeros(tmp_path: Path) -> None:
    case = CASES[3]  # receitas
    row = {
        "SQ_PRESTADOR_CONTAS": "0000000042",
        "NR_CNPJ_PRESTADOR_CONTA": "00000000000191",
        "NR_CPF_CANDIDATO": "00000000191",
        "NR_CPF_CNPJ_DOADOR": "00000000000191",
        "NR_RECIBO_DOACAO": "0001E",
        "NR_DOCUMENTO_DOACAO": "000123",
        "CD_COR_RACA": "01",
    }

    _, lake = _convert(tmp_path, case, rows=[row, row])

    out = pq.read_table(_parquet_da_tabela(lake, case)).to_pylist()[0]
    assert out["sequencial_prestador_contas"] == "0000000042"
    assert out["cnpj_prestador_conta"] == "00000000000191"
    assert out["cpf_candidato"] == "00000000191"
    assert out["cpf_cnpj_doador"] == "00000000000191"
    assert out["numero_recibo_doacao"] == "0001E"
    assert out["numero_documento_doacao"] == "000123"


def test_receipt_markers_of_the_donor_become_null(tmp_path: Path) -> None:
    case = CASES[3]
    _, lake = _convert(tmp_path, case)

    out = pq.read_table(_parquet_da_tabela(lake, case)).to_pylist()[0]
    for coluna in (
        "codigo_cnae_doador",
        "descricao_cnae_doador",
        "sigla_uf_doador",
        "codigo_municipio_tse_doador",
        "nome_municipio_doador",
        "sequencial_candidato_doador",
        "numero_candidato_doador",
        "numero_partido_doador",
        "sigla_partido_doador",
        "numero_documento_doacao",
        "descricao_receita",
        "descricao_natureza_recurso_estimavel",
    ):
        assert out[coluna] is None, coluna
    # -4 (dado pessoal não divulgável) fica literal no CPF do vice; o CPF vem como está.
    assert out["cpf_vice_candidato"] == "-4"
    # Legenda do código de domínio fechado: fica literal.
    assert out["codigo_esfera_partidaria_doador"] == "-1"
    assert out["descricao_esfera_partidaria_doador"] == "#NULO"
    assert out["codigo_cargo_candidato_doador"] == "-1"


def test_receipt_without_donor_originario_has_null_date(tmp_path: Path) -> None:
    case = CASES[4]
    placeholder = {"SQ_RECEITA": "-1", "DT_RECEITA": "", "VR_RECEITA": "0,00"}

    _, lake = _convert(tmp_path, case, rows=[placeholder, {}])

    rows = pq.read_table(_parquet_da_tabela(lake, case)).to_pylist()
    assert rows[0]["sequencial_receita"] is None
    assert rows[0]["data_receita"] is None
    assert rows[0]["valor_receita"] == Decimal("0.00")
    assert rows[0]["nome_doador_originario"] is None
    assert rows[1]["data_receita"] == date(2022, 9, 12)


def test_money_keeps_cents_and_big_values(tmp_path: Path) -> None:
    case = CASES[1]
    rows = [{"VR_BEM_CANDIDATO": "0,05"}, {"VR_BEM_CANDIDATO": "123456789012,99"}]

    _, lake = _convert(tmp_path, case, rows=rows)

    valores = (
        pq.read_table(_parquet_da_tabela(lake, case)).column("valor_bem").to_pylist()
    )
    assert valores == [Decimal("0.05"), Decimal("123456789012.99")]


def test_multiline_free_text_is_one_record(tmp_path: Path) -> None:
    case = CASES[1]
    rows = [
        {"DS_BEM_CANDIDATO": 'APTO "A",\nAV. APODI, 500'},
        {"DS_BEM_CANDIDATO": "#NULO#"},
    ]

    _, lake = _convert(tmp_path, case, rows=rows)

    table = pq.read_table(_parquet_da_tabela(lake, case))
    assert table.num_rows == 2
    assert table.column("descricao_bem").to_pylist() == [
        'APTO "A",\nAV. APODI, 500',
        None,
    ]


def test_diploma_columns_of_both_eras_are_one_column(tmp_path: Path) -> None:
    case = CASES[2]
    header_2018 = [h.replace("_DCONST_DIPLOMA", "_DIPLOMA") for h in case.header]
    rows = [{"ST_VOTO_EM_TRANSITO": "S", "CD_SITUACAO_DIPLOMA": "-3"}, {}]

    result, lake = _convert(tmp_path, case, rows=rows, header=header_2018)

    assert result.errors == []
    arquivo = _parquet_da_tabela(lake, case)
    out = pq.read_table(arquivo).to_pylist()
    assert out[0]["voto_em_transito"] is True
    # O cabeçalho de 2018 (DIPLOMA) cai na mesma coluna do de 2020 em diante (DCONST).
    assert out[0]["codigo_situacao_desconstituicao_diploma"] == "-3"
    assert out[0]["descricao_situacao_desconstituicao_diploma"] == "#NE"
    assert "codigo_situacao_diploma" not in pq.read_schema(arquivo).names
    assert "quantilica.missing_columns" not in (
        pq.read_schema(arquivo).metadata or {}
    ).keys() or not json.loads(
        pq.read_schema(arquivo).metadata[b"quantilica.missing_columns"]
    )
    assert out[0]["tipo_abrangencia"] == "ESTADUAL"


def test_both_eras_give_the_same_schema_and_the_dataset_is_consistent(
    tmp_path: Path,
) -> None:
    case = CASES[2]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    header_2018 = [h.replace("_DCONST_DIPLOMA", "_DIPLOMA") for h in case.header]
    for ano, header in ((2018, header_2018), (2022, case.header)):
        path = raw / case.dataset_id / f"votacao_candidato_munzona_{ano}.zip"
        path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path, "w") as zf:
            zf.writestr(
                f"votacao_candidato_munzona_{ano}_SP.csv",
                _csv(header, [{}, {}], None),
            )

    result = converter.convert(raw, lake, datasets=[case.dataset_id])

    assert (result.converted, result.errors) == (2, [])
    esquemas = {
        tuple((f.name, str(f.type)) for f in pq.read_schema(p))
        for p in _parquets(lake, case.dataset_id)
    }
    assert len(esquemas) == 1
    assert len(next(iter(esquemas))) == 50
    assert check_dataset(lake / SOURCE_ID / case.dataset_id) == []


def test_no_column_of_the_contract_is_declared_twice_for_the_same_header() -> None:
    for dataset_id in DECLARED_DATASETS:
        chaves: dict[str, str] = {}
        for f in contrato(dataset_id).fields:
            for n in f.nome_na_fonte:
                k = chave_de_casamento(n)
                assert k not in chaves, (dataset_id, n, f.name, chaves[k])
                chaves[k] = f.name


def test_municipality_code_is_the_tse_code_as_text(tmp_path: Path) -> None:
    case = CASES[2]
    _, lake = _convert(tmp_path, case, rows=[{"CD_MUNICIPIO": "01015"}, {}])

    codigo = pq.read_table(_parquet_da_tabela(lake, case)).column(
        "codigo_municipio_tse"
    )
    assert codigo.to_pylist()[0] == "01015"


# --- column differences between eras -------------------------------------------


def test_candidates_of_2018_and_2020_have_no_cnpj_column(tmp_path: Path) -> None:
    case = CASES[0]
    header = [h for h in case.header if h != "NR_CNPJ_CANDIDATO"]

    result, lake = _convert(tmp_path, case, header=header)

    assert result.errors == []
    footer = pq.read_schema(_parquet_da_tabela(lake, case)).metadata
    assert json.loads(footer[b"quantilica.missing_columns"]) == ["cnpj_candidato"]
    arquivo = _parquet_da_tabela(lake, case)
    nomes = pq.read_schema(arquivo).names
    assert "cnpj_candidato" not in nomes  # omitida, não gravada como coluna nula
    assert nomes == _nomes_do_cabecalho(case, header)
    assert len(nomes) == len(contrato(case.dataset_id).fields) - 1
    assert pq.ParquetFile(arquivo).metadata.num_rows == 2


def test_extra_column_fails_with_its_name(tmp_path: Path) -> None:
    case = CASES[0]
    header = [*case.header, "NR_NOVA_COLUNA"]
    rows = [{"NR_NOVA_COLUNA": "x"}, {"NR_NOVA_COLUNA": "y"}]

    result, lake = _convert(tmp_path, case, header=header, rows=rows)

    assert result.converted == 0
    assert len(result.errors) == 1
    assert "NR_NOVA_COLUNA" in result.errors[0]
    assert not _parquets(lake, case.dataset_id)


def test_prestacao_columns_are_the_union_of_the_four_tables() -> None:
    uniao = set()
    for header in CABECALHO_PRESTACAO.values():
        uniao |= {chave_de_casamento(h) for h in header}
    declaradas = {
        chave_de_casamento(n)
        for f in contrato("prestacao-contas").fields
        for n in f.nome_na_fonte
    }
    assert uniao == declaradas
    assert len(contrato("prestacao-contas").fields) == 102


# --- cast failures --------------------------------------------------------------------


def test_too_many_invalid_dates_fail_the_file_with_the_column_name(
    tmp_path: Path,
) -> None:
    case = CASES[0]
    rows = [{"DT_NASCIMENTO": "31/02/1972"}, {}]

    result, lake = _convert(tmp_path, case, rows=rows)

    assert result.converted == 0
    assert len(result.errors) == 1
    assert "data_nascimento" in result.errors[0]
    assert "31/02/1972" in result.errors[0]  # os exemplos do motor chegam inteiros
    assert not _parquets(lake, case.dataset_id)


def test_invalid_hour_fails_the_file_with_the_column_name(tmp_path: Path) -> None:
    case = CASES[0]
    rows = [{"HH_GERACAO": "24:00:00"}, {}]

    result, lake = _convert(tmp_path, case, rows=rows)

    assert result.converted == 0
    assert len(result.errors) == 1
    assert "hora_geracao" in result.errors[0]
    assert "24:00:00" in result.errors[0]
    assert not _parquets(lake, case.dataset_id)


def test_few_invalid_values_become_null_and_are_counted(tmp_path: Path) -> None:
    case = CASES[0]
    rows = [{"SQ_CANDIDATO": str(i)} for i in range(3000)]
    rows[0] = {"SQ_CANDIDATO": "0", "DT_NASCIMENTO": "30/01/0972"}  # typo da fonte

    result, lake = _convert(tmp_path, case, rows=rows)

    assert result.errors == []
    arquivo = _parquet_da_tabela(lake, case)
    table = pq.read_table(arquivo)
    assert table.column("data_nascimento")[0].as_py() is None
    assert table.column("data_nascimento")[1].as_py() == date(1972, 9, 25)
    meta = pq.read_schema(arquivo).metadata
    assert json.loads(meta[b"quantilica.cast_nulls"]) == {"data_nascimento": 1}


def test_unknown_flag_value_fails(tmp_path: Path) -> None:
    case = CASES[2]

    result, _ = _convert(tmp_path, case, rows=[{"ST_VOTO_EM_TRANSITO": "Talvez"}, {}])

    assert result.converted == 0
    assert "voto_em_transito" in result.errors[0]


def test_vote_count_with_a_thousands_separator_is_not_ambiguous(tmp_path: Path) -> None:
    case = CASES[2]
    rows = [{"QT_VOTOS_NOMINAIS": "1.234"}, {"QT_VOTOS_NOMINAIS": "0"}]

    _, lake = _convert(tmp_path, case, rows=rows)

    votos = pq.read_table(_parquet_da_tabela(lake, case)).column(
        "quantidade_votos_nominais"
    )
    assert votos.to_pylist() == [1234, 0]


# --- how the contract reaches the lake ------------------------------------------------


def test_second_run_skips_without_reconverting_and_a_new_contract_reconverts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = CASES[0]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _write_raw(raw, case)
    r1 = converter.convert(raw, lake, datasets=["candidatos"])
    r2 = converter.convert(raw, lake, datasets=["candidatos"])
    assert (r1.converted, r1.skipped, r1.errors) == (1, 0, [])
    assert (r2.converted, r2.skipped, r2.errors) == (0, 1, [])

    # Contrato editado sem subir a versão: o sha256 entra na tag e reconverte.
    novo = DataContract.from_toml(
        contrato("candidatos")
        .to_toml()
        .replace('sentinelas = ["#NULO"]', 'sentinelas = ["#NULO", "x"]', 1)
    )
    assert novo.sha256() != contrato("candidatos").sha256()
    real = lake_mod.contrato
    monkeypatch.setattr(
        lake_mod, "contrato", lambda d: novo if d == "candidatos" else real(d)
    )
    r3 = converter.convert(raw, lake, datasets=["candidatos"])
    assert (r3.converted, r3.skipped, r3.errors) == (1, 0, [])
    r4 = converter.convert(raw, lake, datasets=["candidatos"])
    assert (r4.converted, r4.skipped, r4.errors) == (0, 1, [])


def test_text_lake_of_an_older_version_is_rewritten_typed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = CASES[1]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _write_raw(raw, case)
    with monkeypatch.context() as m:  # lake gravado como antes: texto, sem contrato
        m.setattr(lake_mod, "_contrato_do_dataset", lambda _d: None)
        antigo = converter.convert(raw, lake, datasets=["bens-candidatos"])
    assert (antigo.converted, antigo.errors) == (1, [])
    (parquet,) = _parquets(lake, "bens-candidatos")
    assert "vr_bem_candidato" in pq.read_schema(parquet).names

    novo = converter.convert(raw, lake, datasets=["bens-candidatos"])

    assert (novo.converted, novo.skipped, novo.errors) == (1, 0, [])
    (parquet,) = _parquets(lake, "bens-candidatos")
    schema = pq.read_schema(parquet)
    assert "vr_bem_candidato" not in schema.names
    assert str(schema.field("valor_bem").type) == DEC2
    assert check_dataset(lake / SOURCE_ID / "bens-candidatos") == []


def test_dataset_without_contract_is_still_converted_as_text(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    path = raw / "votacao-secao" / "votacao_secao_2022-sp@1.zip"
    path.parent.mkdir(parents=True)
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("votacao_secao.csv", "ANO_ELEICAO;QT_VOTOS\n2022;150\n")

    result = converter.convert(raw, lake)

    assert (result.converted, result.errors) == (1, [])
    (parquet,) = _parquets(lake, "votacao-secao")
    schema = pq.read_schema(parquet)
    assert str(schema.field("qt_votos").type) == "string"
    descriptor = json.loads(
        (lake / SOURCE_ID / "votacao-secao" / "_dataset.json").read_text()
    )
    assert "schema_version" not in descriptor
    assert "votacao-secao" not in converter.datasets()


def test_csv_outside_a_zip_is_typed_too(tmp_path: Path) -> None:
    case = CASES[1]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    csv = raw / "bens-candidatos" / "bem_candidato_2022_SP.csv"
    csv.parent.mkdir(parents=True)
    csv.write_bytes(_csv(case.header, [{}], None))

    result = converter.convert(raw, lake, datasets=["bens-candidatos"])

    assert (result.converted, result.errors) == (1, [])
    (parquet,) = _parquets(lake, "bens-candidatos")
    assert str(pq.read_schema(parquet).field("valor_bem").type) == DEC2
    assert check_dataset(lake / SOURCE_ID / "bens-candidatos") == []


# --- legendas que a fonte documenta com significado próprio ficam literais ----------


@pytest.mark.parametrize(
    ("case", "linha"),
    [
        (
            CASES[0],
            {
                "NR_CPF_CANDIDATO": "-4",  # dado pessoal não divulgável
                "NR_TITULO_ELEITORAL_CANDIDATO": "-4",
                "CD_SITUACAO_CANDIDATURA": "-3",  # #NE: não registrada naquele ano
                "DS_SITUACAO_CANDIDATURA": "#NE",
                "CD_GENERO": "-4",
                "DS_GENERO": "NÃO DIVULGÁVEL",
                "NM_SOCIAL_CANDIDATO": "NÃO DIVULGÁVEL",
            },
        ),
        (
            CASES[3],
            {"NR_CPF_CANDIDATO": "-4", "NR_CPF_VICE_CANDIDATO": "-4"},
        ),
    ],
    ids=["candidatos", "prestacao-receitas"],
)
def test_markers_with_their_own_meaning_stay_literal(
    tmp_path: Path, case: Case, linha: dict[str, str]
) -> None:
    result, lake = _convert(tmp_path, case, rows=[linha, {}])

    assert result.errors == []
    rows = pq.read_table(_parquet_da_tabela(lake, case)).to_pylist()
    for nome_fonte, valor in linha.items():
        coluna = next(
            f.name
            for f in contrato(case.dataset_id).fields
            if chave_de_casamento(nome_fonte)
            in {chave_de_casamento(n) for n in f.nome_na_fonte}
        )
        assert rows[0][coluna] == valor, coluna
    # O vazio de verdade continua nulo: o marcador é outra coisa.
    assert rows[1]["cpf_candidato"] == "00123456789"


def test_blank_markers_become_null_but_not_the_non_disclosable_ones(
    tmp_path: Path,
) -> None:
    case = CASES[0]
    linha = {
        "NM_SOCIAL_CANDIDATO": "#NULO",  # em branco (LEIAME)
        "NR_CNPJ_CANDIDATO": "#NULO",
        "NR_FEDERACAO": "-1",  # #NULO nos campos numéricos
        "NR_CPF_CANDIDATO": "",  # vazio
    }

    _, lake = _convert(tmp_path, case, rows=[linha, {}])

    row = pq.read_table(_parquet_da_tabela(lake, case)).to_pylist()[0]
    assert row["nome_social_candidato"] is None
    assert row["cnpj_candidato"] is None
    assert row["numero_federacao"] is None
    assert row["cpf_candidato"] is None
