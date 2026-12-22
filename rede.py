"""Escolhe a rede de postos com o que se sabia no dia e mede o que ela rendeu depois.

A cada quatro semanas, em cada cidade, uma regra ordena os postos pelos preços das últimas
semanas e fica com os mais baratos. O resultado é medido só nas semanas seguintes, contra
a média de todos os postos pesquisados na cidade naquela semana.
"""

import duckdb
import numpy as np
import pandas as pd

JANELA, HORIZONTE, FATIA, CANDIDATOS, MINIMO = 13, 13, 0.25, 12, 8
MEDIA = "média das últimas 13 semanas"


def escolher(con: duckdb.DuckDBPyConnection, janela=JANELA, minimo=MINIMO, candidatos=CANDIDATOS) -> None:
    """Tabela `candidato`: o que se sabia de cada posto em cada data de escolha."""
    con.execute(f"""
        create or replace temp table candidato as
        with datas as (
            select unnest(generate_series(date '2023-01-01', max(semana), interval 28 day))::date as data from preco
        ), historico as (
            select data, cidade, produto, cnpj, count(*) as vezes, round(avg(diferenca), 6) as media,
                arg_max(diferenca, semana) as ultimo, arg_max(branca, semana) as branca
            from datas join preco on semana between data - {7 * (janela - 1)} and data
            where postos >= {minimo}
            group by all
        )
        select *, count(*) over (partition by data, cidade, produto) as candidatos from historico
        qualify candidatos >= {candidatos}""")


def resultado(con, filtro: str, horizonte=HORIZONTE, minimo=MINIMO, inicio=1) -> pd.DataFrame:
    """Economia em reais por litro de cada escolha: uma linha por data, cidade e combustível."""
    return con.execute(f"""
        with ordem as (
            select *, percent_rank() over (partition by data, cidade, produto order by ultimo) as p_ultimo,
                percent_rank() over (partition by data, cidade, produto order by media) as p_media,
                percent_rank() over (partition by data, cidade, produto
                    order by round(media * vezes / (vezes + 1.0), 6)) as p_desconto
            from candidato
        )
        select o.data, year(o.data) as ano, o.cidade, o.produto, -avg(p.diferenca) as economia,
            -avg(o.media) as prometido_media, -avg(o.ultimo) as prometido_ultimo, avg(p.media_cidade) as preco,
            avg(p.mediana_cidade - p.preco) as contra_mediana
        from ordem o join preco p using (cidade, produto, cnpj)
        where ({filtro}) and p.postos >= {minimo}
            and p.semana between o.data + {7 * inicio} and o.data + {7 * horizonte}
        group by all order by all""").df()


def teto(con, horizonte=HORIZONTE) -> pd.DataFrame:
    """Quem soubesse o preço de todos os postos toda semana e escolhesse de novo a cada uma."""
    return con.execute(f"""
        select data, year(data) as ano, cidade, produto, -avg(diferenca) as economia, avg(media_cidade) as preco
        from (select distinct data, cidade, produto from candidato) join comparavel using (cidade, produto)
        where posicao <= {FATIA} and semana between data + 7 and data + {7 * horizonte}
        group by all order by all""").df()


FILTROS = {
    "só bandeira branca": "o.branca",
    "último preço": f"p_ultimo <= {FATIA}",
    MEDIA: f"p_media <= {FATIA}",
    "média, com desconto para poucos preços": f"p_desconto <= {FATIA}",
}


def por_cidade(df: pd.DataFrame, coluna="economia") -> pd.Series:
    """Cada cidade pesa igual: uma cidade não vale mais por ter sido avaliada mais vezes."""
    return df.groupby("cidade")[coluna].mean()


def intervalo(valores: pd.Series, vezes=2000) -> tuple[float, float]:
    """95% sorteando cidades. As semanas da mesma cidade se parecem e não contam como provas separadas."""
    v = valores.sort_index().to_numpy()
    sorteio = np.random.default_rng(7).integers(0, len(v), (vezes, len(v)))
    return tuple(np.quantile(v[sorteio].mean(axis=1), [0.025, 0.975]))


def centavos(x: float) -> float:
    """O primeiro arredondamento tira o ruído das últimas casas, que muda de um sistema para outro."""
    return round(round(float(x) * 100, 6), 1)


def faixa(valores: pd.Series) -> str:
    a, b = intervalo(valores)
    return f"{centavos(a)} a {centavos(b)}".replace(".", ",")


def comparar(con) -> pd.DataFrame:
    """As regras, no período em que foram comparadas e no seguinte."""
    linhas = []
    resultados = {nome: resultado(con, filtro) for nome, filtro in FILTROS.items()}
    resultados["teto: os 25% mais baratos de cada semana"] = teto(con)
    for nome, df in resultados.items():
        for produto, d in df.groupby("produto"):
            antes, depois = por_cidade(d[d["ano"] <= 2024]), por_cidade(d[d["ano"] > 2024])
            linhas.append((produto, nome, centavos(antes.mean()), centavos(depois.mean()), faixa(depois), len(depois)))
    ordem = {n: i for i, n in enumerate(resultados)}
    colunas = ["combustível", "regra", "2023 e 2024", "2025 e 2026", "intervalo de 95%", "cidades"]
    df = pd.DataFrame(linhas, columns=colunas)
    return df.sort_values(["combustível", "regra"], key=lambda s: s.map(ordem) if s.name == "regra" else s)


def diferencas(con) -> pd.DataFrame:
    """Média das 13 semanas contra as outras duas, na mesma cidade e na mesma data, em 2025 e 2026."""
    base = resultado(con, FILTROS[MEDIA])
    linhas = []
    for outra in ("só bandeira branca", "último preço"):
        junto = base.merge(resultado(con, FILTROS[outra]), on=["data", "cidade", "produto"], suffixes=("", "_o"))
        junto = junto[junto["ano"] > 2024]
        junto["ganho"] = junto["economia"] - junto["economia_o"]
        for produto, d in junto.groupby("produto"):
            v = por_cidade(d, "ganho")
            linhas.append((produto, f"contra {outra}", centavos(v.mean()), faixa(v)))
    return pd.DataFrame(linhas, columns=["combustível", "média das 13 semanas", "centavos a mais", "intervalo de 95%"])


def mesma_regiao(con, minimo=5, candidatos=8) -> pd.DataFrame:
    """A lista ainda economiza sem atravessar a cidade? Escolhe e mede só entre postos da mesma região de CEP.

    Região é a dos três primeiros números do CEP. Só entram cidades com duas ou mais regiões avaliadas.
    A conta na cidade toda usa os mesmos mínimos, menores que os do resto do estudo, para comparar igual com igual.
    """

    def economia(grupo: str) -> pd.DataFrame:
        return con.execute(f"""
            with base as (
                select {grupo} as grupo, cidade, produto, cnpj, semana, count(*) over w as postos,
                    (preco::decimal(9, 3) - avg(preco::decimal(9, 3)) over w)::decimal(9, 6) as diferenca
                from preco window w as (partition by {grupo}, produto, semana)
            ), historico as (
                select data, grupo, cidade, produto, cnpj, round(avg(diferenca), 6) as media
                from (select distinct data from candidato where data >= date '2025-01-01')
                join base on semana between data - {7 * (JANELA - 1)} and data
                where postos >= {minimo} group by all
            ), ordem as (
                select *, percent_rank() over (partition by data, grupo, produto order by media) as p from historico
                qualify count(*) over (partition by data, grupo, produto) >= {candidatos}
            ), escolha as (
                select o.data, grupo, o.cidade, produto, -avg(b.diferenca) as economia
                from ordem o join base b using (grupo, produto, cnpj)
                where p <= {FATIA} and postos >= {minimo} and semana between o.data + 7 and o.data + {7 * HORIZONTE}
                group by all
            )
            select produto, cidade, grupo, avg(economia) as economia from escolha group by all order by all""").df()

    regioes = economia("cidade || regiao").groupby(["produto", "cidade"])["economia"].agg(["mean", "size"])
    regioes = regioes[regioes["size"] >= 2]
    junto = regioes.join(economia("cidade").set_index(["produto", "cidade"])["economia"], how="inner")
    linhas = [
        (produto, len(d), int(d["size"].sum()), centavos(d["economia"].mean()), centavos(d["mean"].mean()), faixa(d["mean"].droplevel(0)))
        for produto, d in junto.groupby("produto")
    ]
    return pd.DataFrame(linhas, columns=["combustível", "cidades", "regiões", "na cidade toda", "na mesma região", "intervalo de 95%"])


def promessa(con) -> pd.DataFrame:
    """O desconto que a lista mostrava no dia e o que chegou nas 13 semanas seguintes."""
    linhas = []
    for nome, coluna in (("último preço", "prometido_ultimo"), (MEDIA, "prometido_media")):
        df = resultado(con, FILTROS[nome])
        for produto, d in df.groupby("produto"):
            p, e = por_cidade(d, coluna).mean(), por_cidade(d).mean()
            linhas.append((produto, nome, centavos(p), centavos(e), round(100 * (1 - e / p), 1)))
    return pd.DataFrame(linhas, columns=["combustível", "regra", "na lista", "na bomba", "% que some"])


def tamanho(con) -> pd.DataFrame:
    """Rede menor economiza mais por litro e deixa menos opções."""
    linhas = []
    for fatia in (0.10, 0.25, 0.50, 0.75):
        df = resultado(con, f"p_media <= {fatia}")
        d = df[df["ano"] > 2024]
        linhas.append((f"{fatia:.0%} mais baratos", *(centavos(por_cidade(g).mean()) for _, g in d.groupby("produto"))))
    return pd.DataFrame(linhas, columns=["rede", *sorted(df["produto"].unique())])


def idade(con) -> pd.DataFrame:
    """A economia conforme a lista envelhece. Só datas com um ano inteiro pela frente, as mesmas em todas as faixas."""
    ultima = con.execute("select max(semana) - 364 from preco").fetchone()[0]
    partes = []
    for a, b in ((1, 4), (5, 13), (14, 26), (27, 39), (40, 52)):
        df = resultado(con, FILTROS[MEDIA], horizonte=b, inicio=a)
        partes.append(df[df["data"] <= pd.Timestamp(ultima)].assign(faixa=f"{a} a {b}", semanas=b - a + 1))
    return pd.concat(partes, ignore_index=True)


def tabela_idade(df: pd.DataFrame) -> pd.DataFrame:
    medias = df.groupby(["faixa", "semanas", "produto", "cidade"])["economia"].mean()
    medias = medias.groupby(["faixa", "semanas", "produto"]).mean().unstack("produto").reset_index("semanas")
    medias = medias.sort_index(key=lambda s: s.str.split().str[0].astype(int))
    return medias


def refazer(df: pd.DataFrame) -> pd.DataFrame:
    """Economia média conforme de quanto em quanto tempo a lista é refeita."""
    medias = tabela_idade(df)
    linhas = []
    for nome, faixas in (("4 semanas", 1), ("13 semanas", 2), ("26 semanas", 3), ("52 semanas", 5)):
        m = medias.iloc[:faixas]
        linhas.append(
            (nome, *(centavos(np.average(m[p], weights=m["semanas"])) for p in medias.columns if p != "semanas"))
        )
    return pd.DataFrame(linhas, columns=["refazer a cada", *(p for p in medias.columns if p != "semanas")])


VEICULOS = {  # premissas: litros por abastecida e quilômetros por litro
    "caminhão": ("DIESEL S10", 300, 2.5),
    "carro a gasolina": ("GASOLINA", 40, 10.0),
}


def valor(con) -> pd.DataFrame:
    """Quanto a rede de 25% rende em 2025 e 2026 e até que desvio compensa."""
    df = resultado(con, FILTROS[MEDIA])
    df = df[df["ano"] > 2024]
    linhas = []
    for veiculo, (produto, litros, consumo) in VEICULOS.items():
        d = df[df["produto"] == produto]
        e, p = por_cidade(d), por_cidade(d, "preco").mean()
        baixo, alto = intervalo(e)
        linhas.append(
            (veiculo, produto, centavos(e.mean()), round(100 * e.mean() / p, 1), round(e.mean() * litros, 1),
             round(e.mean() * litros / (p / consumo), 1), round(baixo * litros / (p / consumo), 1),
             round(alto * litros / (p / consumo), 1))
        )  # fmt: skip
    colunas = ["veículo", "combustível", "centavos por litro", "% do preço", "R$ por abastecida",
               "desvio que empata, km", "de", "até"]  # fmt: skip
    return pd.DataFrame(linhas, columns=colunas)


def cidades(con) -> pd.DataFrame:
    """Onde começar: cidades ordenadas pelo desconto que a lista mostrava antes. O resultado é o de depois."""
    df = resultado(con, FILTROS[MEDIA])
    df = df[df["ano"] > 2024].copy()
    df["posicao"] = df.groupby(["data", "produto"])["prometido_media"].rank(pct=True, ascending=False)
    df["grupo"] = pd.cut(
        df["posicao"], [0, 0.25, 0.5, 0.75, 1], labels=["1. maior desconto", "2", "3", "4. menor desconto"]
    )
    m = df.groupby(["grupo", "produto"], observed=True)["economia"].mean().unstack().map(centavos)
    return m.reset_index()


def por_trimestre(con, produto="DIESEL S10") -> pd.DataFrame:
    """A economia medida na semana em que se abastece, para ver o que o choque de 2026 fez."""
    return con.execute(f"""
        with ordem as (select *, percent_rank() over (partition by data, cidade, produto order by media) as p from candidato),
        semanal as (
            select p.semana, o.cidade, -avg(p.diferenca) as economia, avg(p.media_cidade) as preco
            from ordem o join comparavel p using (cidade, produto, cnpj)
            where o.p <= {FATIA} and produto = '{produto}' and p.semana between o.data + 7 and o.data + 91
            group by all)
        select year(semana) || ' T' || quarter(semana) as trimestre, round(avg(preco), 2) as "preço médio",
            round(100 * avg(economia), 1) as "centavos por litro", count(distinct cidade) as cidades
        from semanal group by 1 order by 1""").df()


def d_base(con) -> pd.DataFrame:
    """A regra do texto no diesel S10, no período de prova."""
    df = resultado(con, FILTROS[MEDIA])
    return df[(df["ano"] > 2024) & (df["produto"] == "DIESEL S10")]


def sensibilidade(con) -> pd.DataFrame:
    """A mesma regra com outras escolhas minhas. Diesel S10, 2025 e 2026."""
    casos = {
        "como no texto": {},
        "histórico de 4 semanas": {"janela": 4},
        "histórico de 26 semanas": {"janela": 26},
        "cidades com 5 postos ou mais na semana": {"minimo": 5, "candidatos": 8},
        "cidades com 15 postos ou mais na semana": {"minimo": 15, "candidatos": 20},
    }
    linhas = []
    for nome, opcoes in casos.items():
        escolher(con, **opcoes)
        df = resultado(con, FILTROS[MEDIA], minimo=opcoes.get("minimo", MINIMO))
        d = df[(df["ano"] > 2024) & (df["produto"] == "DIESEL S10")]
        linhas.append((nome, centavos(por_cidade(d).mean()), faixa(por_cidade(d)), d["cidade"].nunique()))
    escolher(con)
    df = resultado(con, FILTROS[MEDIA] + " and vezes >= 3")
    d = df[(df["ano"] > 2024) & (df["produto"] == "DIESEL S10")]
    linhas.append(("só postos vistos 3 vezes ou mais", centavos(por_cidade(d).mean()), faixa(por_cidade(d)), d["cidade"].nunique()))  # fmt: skip
    v = por_cidade(d_base(con), "contra_mediana")
    linhas.append(("economia contra o posto do meio, e não contra a média", centavos(v.mean()), faixa(v), len(v)))
    return pd.DataFrame(linhas, columns=["escolha", "centavos por litro", "intervalo de 95%", "cidades"])
