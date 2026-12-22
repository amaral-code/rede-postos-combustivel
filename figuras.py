"""Gráficos do README. Uso: python figuras.py (precisa dos dados completos)."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import banco
import rede

AZUL, LARANJA, CINZA_MEDIO = "#257de0", "#f47230", "#a3a3a3"
CINZA, TEXTO, TEXTO_2 = "#d4d4d4", "#191919", "#666666"
PASTA = banco.RAIZ / "figuras"

plt.rcParams.update({
    "savefig.dpi": 200, "font.size": 10, "text.color": TEXTO,
    "axes.edgecolor": CINZA, "axes.labelcolor": TEXTO_2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "x", "axes.axisbelow": True,
    "grid.color": "#ececec", "xtick.color": TEXTO_2, "ytick.color": TEXTO_2, "legend.frameon": False,
})  # fmt: skip


def virgula(valor: float) -> str:
    return f"{valor:.1f}".replace(".", ",")


def titulo(ax, principal, detalhe, x=0.0):
    ax.set_title(principal, loc="left", fontsize=12, fontweight="bold", pad=26, x=x)
    ax.text(x, 1.04, detalhe, transform=ax.transAxes, fontsize=9, color=TEXTO_2)


def salvar(fig, nome):
    fig.savefig(PASTA / nome, bbox_inches="tight")
    plt.close(fig)


def idade(con):
    t = rede.tabela_idade(rede.idade(con))["DIESEL S10"] * 100
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.bar(range(len(t)), t, width=0.6, color=AZUL)
    for i, v in enumerate(t):
        ax.text(i, v + 0.4, virgula(v), ha="center", fontweight="bold")
    ax.set_xticks(range(len(t)), t.index)
    ax.set_ylim(0, 24)
    ax.set_yticks(range(0, 21, 5))
    ax.tick_params(axis="x", length=0, labelcolor=TEXTO)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", visible=True)
    ax.set_xlabel("Semanas depois da escolha")
    ax.set_ylabel("Centavos por litro")
    titulo(ax, "Um ano depois, a lista ainda rende 84% do começo", "Diesel S10: economia dos 25% mais baratos contra a média da cidade")
    salvar(fig, "1-idade-da-lista.png")


def regras(con):
    t = rede.comparar(con)
    t = t[t["combustível"] == "DIESEL S10"].set_index("regra")["2025 e 2026"]
    t = t.drop("média, com desconto para poucos preços").sort_values()
    nomes = {
        rede.MEDIA: "Média das últimas 13 semanas",
        "último preço": "Último preço visto",
        "só bandeira branca": "Só bandeira branca",
        "teto: os 25% mais baratos de cada semana": "Teto: saber todos os\npreços toda semana",
    }
    cores = [AZUL if r == rede.MEDIA else LARANJA if "branca" in r else CINZA_MEDIO for r in t.index]
    fig, ax = plt.subplots(figsize=(7.5, 3))
    ax.barh(range(len(t)), t, height=0.6, color=cores)
    for i, v in enumerate(t):
        ax.text(v + 0.3, i, virgula(v), va="center", fontweight="bold")
    ax.set_yticks(range(len(t)), [nomes[r] for r in t.index])
    ax.tick_params(axis="y", length=0, labelcolor=TEXTO)
    ax.set_xlim(0, 26)
    ax.set_xlabel("Centavos por litro abaixo da média da cidade")
    titulo(ax, "Preço passado escolhe bem melhor do que a bandeira", "Diesel S10, 13 semanas seguintes à escolha, 2025 e 2026", x=-0.33)
    salvar(fig, "2-regras.png")


def choque(con):
    sql = (banco.RAIZ / "consultas" / "06_choque_de_2026.sql").read_text(encoding="utf-8")
    t = con.execute(sql).df()
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    for coluna, nome, cor in (
        ("lista de antes, centavos", "Lista de antes", AZUL),
        ("lista refeita no choque, centavos", "Refeita durante\no choque", LARANJA),
    ):
        ax.plot(t["semana"], t[coluna], color=cor, linewidth=2)
        ax.text(t["semana"].iloc[-1] + pd.Timedelta(days=4), t[coluna].iloc[-1], nome, va="center")
    ax.axvspan(pd.Timestamp("2026-03-08"), pd.Timestamp("2026-03-22"), color="#ececec", linewidth=0)
    ax.text(pd.Timestamp("2026-03-15"), 27.4, "diesel dispara", ha="center", fontsize=9, color=TEXTO_2)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", visible=True)
    ax.set_ylim(0, 30)
    ax.set_xlim(t["semana"].iloc[0], pd.Timestamp("2026-08-05"))
    meses = pd.date_range("2026-03-01", "2026-06-01", freq="MS")
    ax.set_xticks(meses, ["mar", "abr", "mai", "jun"])
    ax.set_ylabel("Economia, centavos por litro")
    titulo(ax, "No choque, a lista perde força. Refazê-la na hora é pior", "Diesel S10 em 2026: economia contra a média da cidade")
    salvar(fig, "3-choque.png")


def cidades(con):
    t = rede.cidades(con)["DIESEL S10"]
    fig, ax = plt.subplots(figsize=(7.5, 3))
    ax.barh(range(4), t, height=0.6, color=[AZUL] + [CINZA_MEDIO] * 3)
    for i, v in enumerate(t):
        ax.text(v + 0.4, i, virgula(v), va="center", fontweight="bold")
    ax.set_yticks(range(4), ["Maior desconto na lista", "Segundo grupo", "Terceiro grupo", "Menor desconto na lista"])
    ax.tick_params(axis="y", length=0, labelcolor=TEXTO)
    ax.invert_yaxis()
    ax.set_xlabel("Centavos por litro nas 13 semanas seguintes")
    titulo(ax, "A cidade pesa mais do que a regra", "Diesel S10, 2025 e 2026: cidades em quatro grupos, separados antes de medir", x=-0.3)
    salvar(fig, "4-cidades.png")


if __name__ == "__main__":
    PASTA.mkdir(exist_ok=True)
    con, _ = banco.abrir()
    rede.escolher(con)
    idade(con)
    regras(con)
    choque(con)
    cidades(con)
