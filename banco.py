"""Monta o DuckDB a partir dos preços da ANP e roda as checagens.

Uso: python banco.py              (dados/bruto, série completa)
     python banco.py --amostra    (dados/amostra, que está no repositório)
"""

import sys
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent
DEVEM_SER_ZERO = (
    "q01_unidade", "q02_preco_impossivel", "q03_cnpj_invalido", "q04_semana_faltando", "q05_produto_faltando",
)  # fmt: skip


class DadoInvalido(Exception):
    """Uma checagem que deve ser zero achou linhas."""


def montar(con: duckdb.DuckDBPyConnection, pasta: Path) -> None:
    for arquivo in sorted((RAIZ / "camadas").glob("*.sql")) + sorted((RAIZ / "qualidade").glob("*.sql")):
        sql = arquivo.read_text(encoding="utf-8")
        con.execute(sql.replace("{pasta}", pasta.as_posix()).replace("{raiz}", RAIZ.as_posix()))


def checar(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    nomes = [n for (n,) in con.execute(
        "select view_name from duckdb_views() where regexp_matches(view_name, '^q[0-9]{2}_') order by 1").fetchall()]  # fmt: skip
    contagem = {n: con.execute(f"select count(*) from {n}").fetchone()[0] for n in nomes}
    erros = {n: q for n, q in contagem.items() if n in DEVEM_SER_ZERO and q}
    if erros:
        raise DadoInvalido(f"Checagens que deviam ser zero: {erros}")
    return contagem


def abrir(amostra: bool = False) -> tuple[duckdb.DuckDBPyConnection, dict[str, int]]:
    """Banco montado e quantas linhas cada checagem achou. Para com erro se uma obrigatória falhar."""
    con = duckdb.connect()
    con.execute("set enable_progress_bar = false")
    montar(con, RAIZ / "dados" / ("amostra" if amostra else "bruto"))
    return con, checar(con)


if __name__ == "__main__":
    con, contagem = abrir(amostra="--amostra" in sys.argv)
    precos, postos, cidades, inicio, fim = con.execute(
        "select count(*), count(distinct cnpj), count(distinct uf || municipio), min(dia), max(dia) from coleta").fetchone()  # fmt: skip
    print(f"{precos:,} preços de {postos:,} postos em {cidades} cidades, de {inicio} a {fim}")
    for nome, quantas in contagem.items():
        print(f"{nome:42} {quantas:>8,}")
