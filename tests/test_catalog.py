"""Catálogo do TSE: datasets do ODSele, apelidos e janela de anos eleitorais.

O catálogo é estático em ``constants.DATASETS`` (nome, prefixo do arquivo, primeiro
ano) e ``client.TseClient`` o expõe. A expansão de arquivos por ano e UF acontece
na execução; os testes travam a declaração e as regras de calendário, sem rede.
"""

from __future__ import annotations

import datetime as dt

import pytest

from tse_fetcher import constants
from tse_fetcher.client import TseClient
from tse_fetcher.constants import ALIASES, DATASETS, DatasetSpec


def test_datasets_declarados_com_chave_coerente() -> None:
    for key, spec in DATASETS.items():
        assert isinstance(spec, DatasetSpec)
        assert spec.key == key, f"{key}: key divergente ({spec.key!r})"
        assert spec.name, f"{key}: sem nome"


def test_prefixo_e_um_nome_de_arquivo_ascii() -> None:
    for key, spec in DATASETS.items():
        assert spec.prefix.isascii(), f"{key}: prefixo não ASCII"
        assert " " not in spec.prefix, f"{key}: prefixo com espaço"
        assert "/" not in spec.prefix, f"{key}: prefixo com barra"


def test_primeiro_ano_e_eleitoral() -> None:
    for key, spec in DATASETS.items():
        assert spec.first_year >= constants.FIRST_ELECTION_YEAR, key
        assert spec.first_year % 2 == 0, f"{key}: primeiro ano não eleitoral"


def test_apelidos_apontam_para_datasets_reais() -> None:
    for alias, destino in ALIASES.items():
        assert destino in DATASETS, f"{alias}: destino desconhecido {destino!r}"
        assert alias not in DATASETS, f"{alias}: apelido colide com dataset"


def test_groups_do_plugin_espelha_o_catalogo() -> None:
    from tse_fetcher.plugin import GROUPS

    assert set(GROUPS) == set(DATASETS)
    for key, info in GROUPS.items():
        assert info["name"] == DATASETS[key].name


def test_election_years_vai_de_1994_ao_ultimo_par_iniciado() -> None:
    assert constants.election_years(dt.date(2026, 12, 9)) == tuple(range(1994, 2027, 2))
    assert constants.election_years(dt.date(2028, 1, 1)) == tuple(range(1994, 2029, 2))
    assert all(ano % 2 == 0 for ano in constants.election_years())


def test_janela_padrao_espera_o_registro_do_ano_corrente() -> None:
    assert constants.default_year_range(dt.date(2026, 8, 14)) == "2018:2024"
    assert constants.default_year_range(dt.date(2026, 8, 15)) == "2018:2026"
    assert constants.default_year_range(dt.date(2027, 1, 1)) == "2018:2026"


def test_list_datasets_ordena_por_chave() -> None:
    chaves = [spec.key for spec in TseClient().list_datasets()]
    assert chaves == sorted(DATASETS)


def test_get_dataset_resolve_apelido_e_rejeita_desconhecido() -> None:
    client = TseClient()
    assert client.get_dataset("receitas").key == "prestacao_contas"
    assert client.get_dataset("despesas").key == "prestacao_contas"
    assert client.get_dataset("candidatos").key == "candidatos"
    with pytest.raises(ValueError, match="Dataset desconhecido"):
        client.get_dataset("nao-existe")
