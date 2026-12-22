"""Preços escritos à mão: poucos postos, conferíveis de cabeça."""

from datetime import date, timedelta

import duckdb
import pandas as pd
import pytest

import banco

DOMINGO = date(2023, 1, 1)


class Fonte:
    """Junta coletas e devolve o banco montado, no mesmo formato dos arquivos da ANP."""

    def __init__(self, pasta):
        self.pasta, self.linhas = pasta, []

    def preco(self, posto, dia, preco, produto="DIESEL S10", cidade="CIDADE A", uf="SP", bandeira="IPIRANGA", unidade="R$ / litro", cep="01000-000"):
        self.linhas.append(
            {
                "uf": uf, "municipio": cidade, "cnpj": f" {posto:02}.000.000/0001-00", "produto": produto,
                "coleta": f"{dia:%d/%m/%Y}", "preco": f"{preco:.2f}".replace(".", ","), "unidade": unidade,
                "bandeira": bandeira, "cep": cep,
            }
        )  # fmt: skip
        return self

    def semana(self, numero, precos, **opcoes):
        """Um preço por posto na segunda-feira da semana `numero`, contada a partir de 01/01/2023."""
        for posto, preco in precos.items():
            self.preco(posto, DOMINGO + timedelta(days=7 * numero + 1), preco, **opcoes)
        return self

    def vazia(self):
        self.linhas.append(dict.fromkeys(self.linhas[0], ""))
        return self

    def montar(self):
        pd.DataFrame(self.linhas).to_parquet(self.pasta / "preco_teste.parquet", index=False)
        con = duckdb.connect()
        banco.montar(con, self.pasta)
        return con


@pytest.fixture
def fonte(tmp_path):
    return Fonte(tmp_path)


@pytest.fixture(scope="session")
def amostra():
    import rede

    con = banco.abrir(amostra=True)[0]
    rede.escolher(con)
    return con


@pytest.fixture(scope="session")
def completa():
    import rede

    if not (banco.RAIZ / "dados/bruto/preco_2025-s2.parquet").exists():
        pytest.skip("sem os dados completos")
    con = banco.abrir()[0]
    rede.escolher(con)
    return con
