"""Roda as checagens, as consultas e as regras, e escreve as respostas em markdown.

Uso: python responder.py               (dados completos -> RESPOSTAS.md)
     python responder.py --amostra     (amostra -> RESPOSTAS_AMOSTRA.md)

O CI regera o arquivo da amostra e falha se ele mudar: é a prova de que o código
publicado é o que produz os números.
"""

import sys
from decimal import Decimal

import banco
import rede


def cabecalho(sql: str) -> str:
    linhas = [linha[2:].strip() for linha in sql.splitlines() if linha.startswith("--")]
    return " ".join(linhas)


def formatar(valor) -> str:
    """Número no jeito brasileiro. Milhar só a partir de 10 mil, para o ano 2026 não virar 2.026."""
    if valor is None or valor != valor:
        return ""
    if isinstance(valor, float | Decimal):
        inteiro, _, decimal = str(valor).partition(".")
        if float(valor) == 0:
            inteiro = "0"
        return f"{inteiro},{decimal or '0'}"
    if isinstance(valor, int) and abs(valor) >= 10000:
        return f"{valor:,}".replace(",", ".")
    return str(valor).replace("|", "/").strip()


def tabela(colunas: list[str], linhas: list[tuple]) -> str:
    saida = ["| " + " | ".join(colunas) + " |", "|" + "---|" * len(colunas)]
    saida += ["| " + " | ".join(formatar(v) for v in linha) + " |" for linha in linhas]
    return "\n".join(saida)


def de_pandas(df) -> str:
    return tabela(list(df.columns), [tuple(linha) for linha in df.astype(object).itertuples(index=False)])


def gerar(amostra: bool) -> str:
    con, contagem = banco.abrir(amostra)
    origem = (
        "Amostra: uma em cada quinze cidades. **Não cite estes números**: servem ao CI."
        if amostra
        else "Série completa, na versão listada em [dados/versoes.csv](dados/versoes.csv)."
    )
    opcao = " --amostra" if amostra else ""
    partes = [f"# Respostas\n\n{origem} Não edite à mão: regere com `python responder.py{opcao}`."]
    rede.escolher(con)
    partes.append(
        "## Qualidade dos dados\n\nLinhas que cada checagem encontrou. De q01 a q05, qualquer valor acima de zero para a carga.\n\n"
        + tabela(["checagem", "linhas"], [(f"`{n}`", q) for n, q in contagem.items()])
    )
    for arquivo in sorted((banco.RAIZ / "consultas").glob("*.sql")):
        sql = arquivo.read_text(encoding="utf-8")
        r = con.execute(sql)
        colunas = [c[0] for c in r.description]
        partes.append(
            f"## {arquivo.stem.replace('_', ' ')}\n\n{cabecalho(sql)}\n\n"
            f"[SQL](consultas/{arquivo.name})\n\n{tabela(colunas, r.fetchall())}"
        )
    codigo = "\n\n[Código](rede.py)\n\n"
    partes.append(
        "## 11 que regra escolhe melhor\n\nPergunta: escolhendo os 25% mais baratos de cada cidade a cada quatro semanas, quantos "
        "centavos por litro cada regra economiza nas 13 semanas seguintes, contra a média da cidade? As regras foram comparadas "
        "em 2023 e 2024; 2025 e 2026 são a prova. O intervalo sorteia cidades."
        + codigo
        + de_pandas(rede.comparar(con))
        + "\n\nA média das 13 semanas contra as outras, na mesma cidade e na mesma data, em 2025 e 2026:\n\n"
        + de_pandas(rede.diferencas(con))
    )
    partes.append(
        "## 12 o desconto da lista e o da bomba\n\nPergunta: quanto do desconto que a lista mostra no dia chega nas semanas "
        "seguintes? Escolher pelo menor preço também escolhe quem estava barato por acaso." + codigo + de_pandas(rede.promessa(con))
    )
    partes.append(
        "## 13 tamanho da rede\n\nPergunta: quanto se perde ao credenciar mais postos? Centavos por litro em 2025 e 2026."
        + codigo
        + de_pandas(rede.tamanho(con))
    )
    idade = rede.idade(con)
    envelhece = rede.tabela_idade(idade).drop(columns="semanas").map(rede.centavos).rename_axis("semanas depois").reset_index()
    partes.append(
        "## 14 de quanto em quanto tempo refazer\n\nPergunta: quanto a lista perde ao envelhecer? Centavos por litro, só com "
        "escolhas que têm um ano inteiro pela frente."
        + codigo
        + de_pandas(envelhece)
        + "\n\nEconomia média de quem refaz a lista a cada tanto tempo:\n\n"
        + de_pandas(rede.refazer(idade))
    )
    partes.append(
        "## 15 valor e desvio\n\nPergunta: até quantos quilômetros a mais compensa rodar para usar a rede? Premissas: o caminhão "
        "abastece 300 litros e faz 2,5 km por litro; o carro, 40 litros e 10 km por litro. Conta só o combustível, ida e volta. "
        "O intervalo sorteia cidades, com o preço e as premissas fixos." + codigo + de_pandas(rede.valor(con))
        + "\n\nE se o posto barato for longe? A mesma escolha, feita e medida só entre postos com os três primeiros números do CEP "
        "iguais, em cidades com duas ou mais regiões avaliadas. Centavos por litro em 2025 e 2026; o intervalo é o da mesma região:\n\n"
        + de_pandas(rede.mesma_regiao(con))
    )
    partes.append(
        "## 16 por onde começar\n\nPergunta: dá para saber antes em que cidades a lista rende mais? As cidades são separadas em "
        "quatro grupos pelo desconto que a lista mostrava no dia; os centavos são os das 13 semanas seguintes, em 2025 e 2026."
        + codigo
        + de_pandas(rede.cidades(con))
    )
    partes.append(
        "## 17 trimestre a trimestre\n\nPergunta: a economia no diesel S10 aguenta quando o preço dispara?"
        + codigo
        + de_pandas(rede.por_trimestre(con))
    )
    partes.append(
        "## 18 e se as escolhas fossem outras\n\nPergunta: o resultado depende das escolhas do estudo? Diesel S10, 2025 e 2026. "
        "Muda uma por vez." + codigo + de_pandas(rede.sensibilidade(con))
    )
    return "\n\n".join(partes) + "\n"


if __name__ == "__main__":
    amostra = "--amostra" in sys.argv
    destino = banco.RAIZ / ("RESPOSTAS_AMOSTRA.md" if amostra else "RESPOSTAS.md")
    destino.write_text(gerar(amostra), encoding="utf-8", newline="\n")
    print(f"{destino.name} gravado")
