"""Consultas na amostra e, quando há dados completos, as conclusões do README."""

import pandas as pd
import pytest

import banco
import rede
import responder

CONSULTAS = sorted((banco.RAIZ / "consultas").glob("*.sql"))


@pytest.mark.parametrize("arquivo", CONSULTAS, ids=lambda a: a.stem)
def test_consulta_roda_e_explica_o_que_faz(amostra, arquivo):
    sql = arquivo.read_text(encoding="utf-8")
    assert [r.split(":")[0] for r in sql.splitlines()[:3]] == ["-- Pergunta", "-- Por que importa", "-- Técnica"]
    assert amostra.execute(sql).fetchall()


def rodar(con, inicio):
    return con.execute(next(a for a in CONSULTAS if a.stem.startswith(inicio)).read_text(encoding="utf-8")).df()


def em_pandas():
    """A tabela `preco` refeita do parquet, sem as camadas SQL."""
    p = pd.read_parquet(banco.RAIZ / "dados/amostra/preco_amostra.parquet")
    dia = pd.to_datetime(p["coleta"], format="%d/%m/%Y")
    p["semana"] = dia - pd.to_timedelta((dia.dt.day_of_week + 1) % 7, unit="D")
    p["preco"] = p["preco"].str.replace(",", ".").astype(float)
    p["cnpj"] = p["cnpj"].str.replace(r"\D", "", regex=True)  # um dos arquivos vem sem a pontuação
    p["cidade"] = p["uf"] + "-" + p["municipio"]
    p = p.groupby(["cidade", "cnpj", "produto", "semana"], as_index=False)["preco"].min()
    grupo = p.groupby(["cidade", "produto", "semana"])["preco"]
    return p.assign(postos=grupo.transform("size"), diferenca=p["preco"] - grupo.transform("mean"), media_cidade=grupo.transform("mean"))


def test_media_bate_com_a_planilha_da_anp(amostra):
    r = rodar(amostra, "10")
    assert r["médias"].sum() > 10_000
    assert r["% iguais em até um centavo"].min() > 99


def test_economia_refeita_em_pandas(amostra):
    """A regra da média, uma data e um combustível, do parquet até a economia."""
    p, data = em_pandas(), pd.Timestamp("2025-04-20")
    p = p[(p["postos"] >= 8) & (p["produto"] == "GASOLINA")]
    antes = p[(p["semana"] <= data) & (p["semana"] >= data - pd.Timedelta(weeks=12))]
    media = antes.groupby(["cidade", "cnpj"])["diferenca"].mean().round(6).reset_index()
    tamanho = media.groupby("cidade")["diferenca"].transform("size")
    posicao = (media.groupby("cidade")["diferenca"].rank(method="min") - 1) / (tamanho - 1)
    lista = media[(posicao <= 0.25) & (tamanho >= 12)][["cidade", "cnpj"]]
    depois = p[(p["semana"] > data) & (p["semana"] <= data + pd.Timedelta(weeks=13))]
    esperado = -depois.merge(lista, on=["cidade", "cnpj"]).groupby("cidade")["diferenca"].mean()
    r = rede.resultado(amostra, rede.FILTROS[rede.MEDIA])
    r = r[(r["data"] == data) & (r["produto"] == "GASOLINA")].set_index("cidade")["economia"]
    assert len(r) >= 5
    pd.testing.assert_series_equal(r, esperado, check_names=False, check_index_type=False, atol=1e-5)


def test_mesmo_resultado_com_uma_ou_varias_threads():
    """A soma em paralelo não pode mudar quem entra na lista."""
    listas = []
    for threads in (1, 4, 4):
        con = banco.abrir(amostra=True)[0]
        con.execute(f"set threads = {threads}")
        rede.escolher(con)
        listas.append(con.execute("select * from candidato order by all").fetchall())
    assert listas[0] == listas[1] == listas[2]


def test_respostas_da_amostra_estao_em_dia():
    assert responder.gerar(True) == (banco.RAIZ / "RESPOSTAS_AMOSTRA.md").read_text(encoding="utf-8")


# ---- com a série completa ----


def test_a_media_ganha_da_bandeira_e_do_ultimo_preco(completa):
    d = rede.diferencas(completa)
    assert (d["intervalo de 95%"].str.split(" a ").str[0].str.replace(",", ".").astype(float) > 0).all()


def test_nenhuma_regra_passa_do_teto(completa):
    r = rede.comparar(completa).pivot(index="regra", columns="combustível", values="2025 e 2026")
    assert (r.loc["teto: os 25% mais baratos de cada semana"] == r.max()).all()


def test_lista_de_um_ano_ainda_rende_mais_de_80_por_cento(completa):
    t = rede.tabela_idade(rede.idade(completa)).drop(columns="semanas")
    assert (t.iloc[-1] / t.iloc[0]).min() > 0.8


def test_cidade_com_mais_desconto_continua_rendendo_mais(completa):
    c = rede.cidades(completa).set_index("grupo")
    assert all(c[produto].is_monotonic_decreasing for produto in c)


def test_choque_derruba_a_economia_e_ela_volta(completa):
    r = rodar(completa, "06").set_index("semana")["lista de antes, centavos"]
    assert r["2026-03-15"] < 0.4 * r["2026-02-22"]
    assert r.iloc[-1] > 0.7 * r["2026-02-22"]
