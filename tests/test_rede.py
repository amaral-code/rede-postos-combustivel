"""Regras de escolha com cidades montadas à mão. São 12 postos; os 25% mais baratos são os postos 1, 2 e 3."""

import pandas as pd
import pytest

import rede

NORMAL = {p: 6.00 + p / 100 for p in range(1, 13)}


def economia(con, regra=rede.MEDIA, **opcoes):
    return rede.resultado(con, rede.FILTROS[regra], **opcoes)


def test_economia_e_a_da_semana_seguinte(fonte):
    con = fonte.semana(0, NORMAL).semana(1, NORMAL).montar()
    rede.escolher(con)
    df = economia(con)
    assert len(df) == 1
    # média da cidade 6,065; média dos postos 1, 2 e 3 é 6,02
    assert df["economia"][0] == pytest.approx(0.045)


def test_preco_da_semana_da_escolha_nao_conta_no_resultado(fonte):
    con = fonte.semana(0, NORMAL).montar()
    rede.escolher(con)
    assert economia(con).empty


def test_escolha_nao_enxerga_o_futuro(fonte):
    """Na semana 1 a ordem se inverte: quem foi escolhido na semana 0 passa a custar mais."""
    con = fonte.semana(0, NORMAL).semana(1, {p: 6.13 - p / 100 for p in NORMAL}).montar()
    rede.escolher(con)
    assert economia(con)["economia"][0] == pytest.approx(-0.045)


def test_media_resiste_a_uma_promocao_e_o_ultimo_preco_nao(fonte):
    """O posto 12 é o mais caro e faz promoção só na semana da escolha."""
    for s in range(4):
        fonte.semana(s, NORMAL)
    fonte.semana(4, NORMAL | {12: 5.90}).semana(5, NORMAL)
    con = fonte.montar()
    rede.escolher(con)

    def na_data(regra):
        df = economia(con, regra)
        return df.loc[df["data"] == "2023-01-29", "economia"].item()

    assert na_data(rede.MEDIA) == pytest.approx(0.045)
    # postos 12, 1 e 2: média 6,05
    assert na_data("último preço") == pytest.approx(0.015)


def test_historico_velho_demais_fica_fora(fonte):
    con = fonte.semana(0, NORMAL).semana(16, {p: 6 for p in NORMAL}).semana(17, NORMAL).montar()
    rede.escolher(con)
    r = con.execute("select max(vezes), max(abs(media)) from candidato where data = '2023-04-23'").fetchone()
    assert r == (1, 0.0)


def test_cidade_com_poucos_candidatos_fica_fora(fonte):
    onze = {p: v for p, v in NORMAL.items() if p < 12}
    con = fonte.semana(0, onze).semana(1, onze).montar()
    rede.escolher(con)
    assert con.execute("select count(*) from candidato").fetchone() == (0,)


def test_teto_olha_todos_os_postos_e_nao_so_os_candidatos(fonte):
    """Um posto que só aparece depois da escolha e é o mais barato entra no teto."""
    con = fonte.semana(0, NORMAL).semana(1, NORMAL | {20: 5.00}).montar()
    rede.escolher(con)
    media = (sum(NORMAL.values()) + 5) / 13
    esperado = media - (5.00 + 6.01 + 6.02 + 6.03) / 4
    assert rede.teto(con)["economia"][0] == pytest.approx(esperado)


def test_posto_muito_caro_muda_a_media_e_nao_a_mediana(fonte):
    caro = NORMAL | {12: 9.00}
    con = fonte.semana(0, NORMAL).semana(1, caro).montar()
    rede.escolher(con)
    df = economia(con)
    assert df["economia"][0] == pytest.approx(0.045 + (9.00 - 6.12) / 12)
    assert df["contra_mediana"][0] == pytest.approx(0.045)


def test_bandeira_branca(fonte):
    for s in (0, 1):
        fonte.semana(s, {p: v for p, v in NORMAL.items() if p > 1}).semana(s, {1: NORMAL[1]}, bandeira="BRANCA")
    con = fonte.montar()
    rede.escolher(con)
    assert economia(con, "só bandeira branca")["economia"][0] == pytest.approx(0.055)


def test_cidade_pesa_igual_mesmo_avaliada_mais_vezes():
    df = pd.DataFrame({"cidade": ["A", "A", "A", "B"], "economia": [0.1, 0.1, 0.1, 0.3]})
    assert rede.por_cidade(df).mean() == pytest.approx(0.2)


def test_intervalo_contem_a_media_e_nao_muda_entre_execucoes():
    v = pd.Series([0.1, 0.2, 0.3, 0.4, 0.5], index=list("ABCDE"))
    a, b = rede.intervalo(v)
    assert 0.1 < a < 0.3 < b < 0.5
    assert rede.intervalo(v.sample(frac=1, random_state=1)) == (a, b)


@pytest.mark.parametrize("ruido", [-1e-15, 0, 1e-15])
def test_arredondamento_ignora_ruido_na_ultima_casa(ruido):
    assert rede.centavos(0.1825 + ruido) == rede.centavos(0.1825)


def test_desvio_que_empata():
    """R$ 60 de economia, diesel a R$ 6 e 2,5 km por litro: cada km custa R$ 2,40 e o empate é em 25 km."""
    produto, litros, consumo = rede.VEICULOS["caminhão"]
    assert (produto, 0.20 * litros / (6 / consumo)) == ("DIESEL S10", pytest.approx(25))


def test_bairro_caro_nao_vira_economia_na_mesma_regiao(fonte):
    """Todo posto cobra 6,00 numa região e 7,00 na outra: atravessar a cidade economiza, ficar na região não."""
    for s in range(105, 122):
        fonte.semana(s, {p: 6 for p in range(1, 9)}, cep="01000-000").semana(s, {p: 7 for p in range(11, 19)}, cep="02000-000")
    con = fonte.montar()
    rede.escolher(con)
    r = rede.mesma_regiao(con).iloc[0]
    assert (r["cidades"], r["regiões"]) == (1, 2)
    assert (r["na cidade toda"], r["na mesma região"]) == (50.0, 0.0)


def test_mesma_regiao_ainda_economiza(completa):
    r = rede.mesma_regiao(completa)
    assert (r["na mesma região"] > 0.8 * r["na cidade toda"]).all()
