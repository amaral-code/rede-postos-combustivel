"""Camadas e checagens com erros plantados."""

from datetime import date

import duckdb
import pytest

import banco

OITO = {p: 6.00 for p in range(1, 9)}


def tres_produtos(fonte):
    for produto in ("DIESEL S10", "GASOLINA", "ETANOL"):
        fonte.semana(0, OITO, produto=produto)
    return fonte


def test_diferenca_para_a_media_da_cidade(fonte):
    con = fonte.semana(0, {1: 5.00, 2: 6.00, 3: 7.00}).montar()
    linhas = con.execute("select cnpj[:2], media_cidade, postos, diferenca, posicao from preco order by 1").fetchall()
    assert linhas == [("01", 6.0, 3, -1.0, 0.0), ("02", 6.0, 3, 0.0, 0.5), ("03", 6.0, 3, 1.0, 1.0)]


def test_semana_vai_de_domingo_a_sabado(fonte):
    con = fonte.preco(1, date(2023, 1, 1), 6).preco(1, date(2023, 1, 7), 6).preco(1, date(2023, 1, 8), 6).montar()
    semanas = [s for (s,) in con.execute("select semana from coleta order by dia").fetchall()]
    assert semanas == [date(2023, 1, 1), date(2023, 1, 1), date(2023, 1, 8)]


def test_posto_repetido_na_semana_fica_com_o_menor_preco(fonte):
    con = fonte.preco(1, date(2023, 1, 2), 6.10).preco(1, date(2023, 1, 4), 5.90).montar()
    assert con.execute("select preco from preco").fetchall() == [(5.9,)]
    assert con.execute("select count(*) from q07_posto_repetido_na_semana").fetchone() == (1,)


def test_cnpj_sem_pontuacao_nao_cria_outro_posto(fonte):
    fonte.semana(0, {1: 6}).semana(1, {1: 6})
    fonte.linhas[1]["cnpj"] = "01000000000100"
    assert fonte.montar().execute("select count(distinct cnpj) from preco").fetchone() == (1,)


def test_mesma_cidade_em_estados_diferentes_nao_se_mistura(fonte):
    con = fonte.semana(0, {1: 5}, uf="SP").semana(0, {2: 7}, uf="PR").montar()
    assert con.execute("select distinct diferenca from preco").fetchall() == [(0.0,)]


def test_cidade_com_poucos_postos_fica_fora_da_comparacao(fonte):
    con = fonte.semana(0, {p: 6 for p in range(1, 8)}).semana(0, OITO, cidade="CIDADE B").montar()
    assert con.execute("select distinct cidade from comparavel").fetchall() == [("SP-CIDADE B",)]


def test_linha_vazia_e_contada_e_nao_entra(fonte):
    con = tres_produtos(fonte).vazia().montar()
    assert banco.checar(con)["q06_linha_vazia"] == 1
    assert con.execute("select count(*) from coleta").fetchone() == (24,)


def test_dados_certos_passam(fonte):
    contagem = banco.checar(tres_produtos(fonte).montar())
    assert all(contagem[n] == 0 for n in banco.DEVEM_SER_ZERO)


@pytest.mark.parametrize(
    ("checagem", "estrago"),
    [
        ("q01_unidade", lambda f: f.preco(9, date(2023, 1, 2), 6, unidade="R$ / m³")),
        ("q02_preco_impossivel", lambda f: f.preco(9, date(2023, 1, 2), 59.9)),
        ("q03_cnpj_invalido", lambda f: f.preco(123, date(2023, 1, 2), 6)),
        ("q04_semana_faltando", lambda f: f.semana(2, OITO)),
        ("q05_produto_faltando", lambda f: f.semana(1, OITO).semana(2, OITO).semana(3, OITO).semana(4, OITO).semana(5, OITO)),
    ],
)
def test_erro_plantado_para_a_carga(fonte, checagem, estrago):
    estrago(tres_produtos(fonte))
    with pytest.raises(banco.DadoInvalido, match=checagem):
        banco.checar(fonte.montar())


def test_preco_que_nao_e_numero_para_a_carga(fonte):
    fonte.semana(0, OITO).linhas[0]["preco"] = "seis"
    with pytest.raises(duckdb.ConversionException):
        fonte.montar()


def test_data_impossivel_para_a_carga(fonte):
    fonte.semana(0, OITO).linhas[0]["coleta"] = "31/02/2023"
    with pytest.raises(duckdb.ConversionException, match="2023-2-31"):
        fonte.montar()


def test_preco_fora_do_padrao_da_cidade_e_avisado(fonte):
    con = fonte.semana(0, OITO | {8: 9.00}).montar()
    assert con.execute("select cnpj[:2] from q08_longe_da_media_da_cidade").fetchall() == [("08",)]


def test_cnpj_em_duas_cidades_vira_dois_postos(fonte):
    con = fonte.semana(0, {1: 6}).semana(0, {1: 6}, cidade="CIDADE B").montar()
    assert con.execute("select count(*) from q09_cnpj_em_duas_cidades").fetchone() == (1,)
    assert con.execute("select count(*) from preco").fetchone() == (2,)
