"""Gera dados/amostra: uma em cada quinze cidades, com todas as semanas. É o que o CI carrega.

A escolha é pelo hash do nome, e não pelo preço, mas são poucas cidades: os números da
amostra não valem para o país.
"""

import hashlib

import pandas as pd

from anp import BRUTO, RAIZ


def main() -> None:
    df = pd.concat([pd.read_parquet(a) for a in sorted(BRUTO.glob("preco_*.parquet"))], ignore_index=True)
    cidades = (df["uf"] + "-" + df["municipio"]).where(df["produto"] != "")
    fica = {c for c in cidades.dropna().unique() if int(hashlib.md5(c.encode()).hexdigest(), 16) % 15 == 0}
    df = df[cidades.isin(fica)].sort_values(["uf", "municipio", "cnpj", "produto"], kind="stable")
    destino = RAIZ / "dados" / "amostra" / "preco_amostra.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, compression="zstd", compression_level=19, index=False)
    print(f"{len(df):,} preços de {len(fica)} cidades")


if __name__ == "__main__":
    main()
