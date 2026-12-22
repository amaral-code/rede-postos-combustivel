"""Baixa os preços por posto da ANP e guarda em parquet só o que a análise usa.

Uso: python extrair/anp.py

A página da ANP lista um pacote por semestre e, enquanto o semestre não fecha, dois
arquivos por mês (gasolina e etanol; diesel e GNV). O nome dos arquivos muda de um mês
para outro, por isso os endereços são lidos da página, e não montados aqui.

O servidor não informa ETag nem data de alteração. A versão usada fica registrada em
dados/versoes.csv pelo tamanho e pelo SHA-256, e um arquivo só é baixado de novo quando
o tamanho no servidor muda. O parquet guarda tudo como texto, igual à fonte.
"""

import csv
import hashlib
import io
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

RAIZ = Path(__file__).resolve().parents[1]
BRUTO = RAIZ / "dados" / "bruto"
VERSOES = RAIZ / "dados" / "versoes.csv"
PAGINA = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis"
INICIO = "2022-07"
PRODUTOS = {"DIESEL S10", "GASOLINA", "ETANOL"}
# razão social, rua e bairro não entram: a análise não precisa deles
COLUNAS = {
    "Estado - Sigla": "uf", "Municipio": "municipio", "CNPJ da Revenda": "cnpj", "Produto": "produto",
    "Data da Coleta": "coleta", "Valor de Venda": "preco", "Unidade de Medida": "unidade", "Bandeira": "bandeira",
    "Cep": "cep",
}  # fmt: skip
CAMPOS_VERSAO = ["periodo", "arquivo", "bytes", "sha256"]


class ArquivoInesperado(Exception):
    """A fonte mudou de formato."""


def sessao() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"  # sem isso o servidor recusa
    s.mount("https://", HTTPAdapter(max_retries=Retry(5, backoff_factor=2, status_forcelist=[502, 503, 504])))
    return s


def escolher(pagina: str) -> dict[str, str]:
    """Endereço de cada período. O mês só entra se o semestre dele ainda não foi publicado."""
    enderecos = sorted(set(re.findall(r'href="([^"]+/shpc/ds[^"]+\.(?:csv|zip))"', pagina)))
    escolhidos, semestres = {}, set()
    for url in enderecos:
        if m := re.search(r"/ca-(\d{4})-0([12])\.zip$", url):
            ano, metade = m[1], int(m[2])
            meses = {f"{ano}-{mes:02}" for mes in range(6 * metade - 5, 6 * metade + 1)}
            if max(meses) >= INICIO:
                semestres |= meses
                escolhidos[f"{ano}-s{metade}"] = url
    for url in enderecos:
        m = re.search(r"/dsan/(\d{4})/(?:(\d\d)-.*|.*-(\d\d))\.csv$", url)
        combustivel = re.search(r"gasolina-etanol|diesel-gnv", url)
        if m and combustivel:
            mes = f"{m[1]}-{m[2] or m[3]}"
            if mes >= INICIO and mes not in semestres:
                escolhidos[f"{mes}-{combustivel[0]}"] = url
    return escolhidos


def ler(conteudo: bytes) -> pd.DataFrame:
    """CSV da ANP em texto. Linhas vazias ficam, para a checagem contar; produto fora do escopo sai."""
    df = pd.read_csv(io.BytesIO(conteudo), sep=";", dtype="str", encoding="utf-8-sig", keep_default_na=False)
    if faltam := set(COLUNAS) - set(df.columns):
        raise ArquivoInesperado(f"faltam colunas: {sorted(faltam)}")
    df = df[list(COLUNAS)].rename(columns=COLUNAS)
    return df[df["produto"].isin(PRODUTOS | {""})]


def abrir(conteudo: bytes) -> bytes:
    if not zipfile.is_zipfile(io.BytesIO(conteudo)):
        return conteudo
    with zipfile.ZipFile(io.BytesIO(conteudo)) as z:
        nomes = z.namelist()
        if len(nomes) != 1:
            raise ArquivoInesperado(f"o pacote devia ter um arquivo e tem {len(nomes)}")
        return z.read(nomes[0])


def baixar(s: requests.Session, periodo: str, url: str, conhecida: dict | None) -> dict:
    destino = BRUTO / f"preco_{periodo}.parquet"
    if conhecida and destino.exists():
        tamanho = s.head(url, timeout=60, allow_redirects=True).headers.get("Content-Length")
        if tamanho == conhecida["bytes"]:
            return conhecida
    resposta = s.get(url, timeout=300)
    resposta.raise_for_status()
    parcial = destino.with_suffix(".parcial")
    ler(abrir(resposta.content)).to_parquet(parcial, compression="zstd", index=False)
    parcial.replace(destino)
    print(f"{periodo}: {len(resposta.content) / 1e6:.1f} MB")
    valores = periodo, url.rsplit("/", 1)[1], str(len(resposta.content)), hashlib.sha256(resposta.content).hexdigest()
    return dict(zip(CAMPOS_VERSAO, valores))


def main() -> None:
    BRUTO.mkdir(parents=True, exist_ok=True)
    s = sessao()
    pagina = s.get(PAGINA, timeout=60)
    pagina.raise_for_status()
    enderecos = escolher(pagina.text)
    conhecidas = {}
    if VERSOES.exists():
        with VERSOES.open(encoding="utf-8", newline="") as f:
            conhecidas = {v["periodo"]: v for v in csv.DictReader(f)}
    with ThreadPoolExecutor(4) as fila:
        versoes = list(fila.map(lambda p: baixar(s, p, enderecos[p], conhecidas.get(p)), sorted(enderecos)))
    # quando o semestre fecha, os meses dele saem: ficar com os dois contaria cada preço duas vezes
    for arquivo in BRUTO.glob("preco_*.parquet"):
        if arquivo.stem.removeprefix("preco_") not in enderecos:
            arquivo.unlink()
    with VERSOES.open("w", encoding="utf-8", newline="") as f:
        saida = csv.DictWriter(f, CAMPOS_VERSAO, lineterminator="\n")
        saida.writeheader()
        saida.writerows(versoes)


if __name__ == "__main__":
    main()
