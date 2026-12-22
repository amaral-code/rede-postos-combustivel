"""Baixa as médias semanais por município que a ANP publica em planilha, para conferência.

Uso: python extrair/oficial.py

São os mesmos postos, mas com a conta feita pela ANP. Serve para provar que a leitura, a
semana e a média daqui estão certas. Não é uma segunda pesquisa.
"""

import io
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import openpyxl
import pandas as pd

from anp import RAIZ, sessao

PASTA = (
    "https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/"
    "precos-revenda-e-de-distribuicao-combustiveis/shlp/semanal/"
)
PLANILHAS = ("semanal-municipio-2024-2025.xlsx", "semanal-municipios-2026.xlsx")
PRODUTOS = {"OLEO DIESEL S10": "DIESEL S10", "GASOLINA COMUM": "GASOLINA", "ETANOL HIDRATADO": "ETANOL"}
ESTADOS = dict(
    zip(
        "ACRE,ALAGOAS,AMAPA,AMAZONAS,BAHIA,CEARA,DISTRITO FEDERAL,ESPIRITO SANTO,GOIAS,MARANHAO,MATO GROSSO,"
        "MATO GROSSO DO SUL,MINAS GERAIS,PARA,PARAIBA,PARANA,PERNAMBUCO,PIAUI,RIO DE JANEIRO,RIO GRANDE DO NORTE,"
        "RIO GRANDE DO SUL,RONDONIA,RORAIMA,SANTA CATARINA,SAO PAULO,SERGIPE,TOCANTINS".split(","),
        "AC,AL,AP,AM,BA,CE,DF,ES,GO,MA,MT,MS,MG,PA,PB,PR,PE,PI,RJ,RN,RS,RO,RR,SC,SP,SE,TO".split(","),
    )
)


def sem_acento(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().strip().upper()


def ler(conteudo: bytes) -> pd.DataFrame:
    """A tabela começa depois de um cabeçalho de tamanho variável, na linha de 'DATA INICIAL'."""
    linhas = openpyxl.load_workbook(io.BytesIO(conteudo), read_only=True).worksheets[0].iter_rows(values_only=True)
    colunas = next(linha for linha in linhas if linha[0] == "DATA INICIAL")
    df = pd.DataFrame(linhas, columns=colunas)
    df = df[df["PRODUTO"].map(lambda p: sem_acento(str(p)) in PRODUTOS)]
    return pd.DataFrame(
        {
            "semana": pd.to_datetime(df["DATA INICIAL"]).dt.date,
            "uf": df["ESTADO"].map(lambda e: ESTADOS[sem_acento(e)]),
            "municipio": df["MUNICÍPIO"].map(sem_acento),
            "produto": df["PRODUTO"].map(lambda p: PRODUTOS[sem_acento(p)]),
            "postos": df["NÚMERO DE POSTOS PESQUISADOS"].astype("int32"),
            "media": df["PREÇO MÉDIO REVENDA"].astype("float64"),
        }
    )


def main() -> None:
    s = sessao()
    with ThreadPoolExecutor(2) as fila:
        respostas = list(fila.map(lambda nome: s.get(PASTA + nome, timeout=300), PLANILHAS))
    for resposta in respostas:
        resposta.raise_for_status()
    df = pd.concat([ler(r.content) for r in respostas]).sort_values(["semana", "uf", "municipio", "produto"])
    df.to_parquet(RAIZ / "dados" / "oficial.parquet", compression="zstd", compression_level=19, index=False)
    print(f"{len(df):,} médias de {df['semana'].min()} a {df['semana'].max()}")


if __name__ == "__main__":
    main()
