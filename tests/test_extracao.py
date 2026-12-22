"""Leitura dos arquivos e escolha dos endereços, sem internet."""

import io
import zipfile

import openpyxl
import pytest

import anp
import oficial

BASE = "https://www.gov.br/anp/x/shpc"
CABECALHO = (
    "Regiao - Sigla;Estado - Sigla;Municipio;Revenda;CNPJ da Revenda;Nome da Rua;Numero Rua;Complemento;Bairro;Cep;"
    "Produto;Data da Coleta;Valor de Venda;Valor de Compra;Unidade de Medida;Bandeira"
)


def pagina(*caminhos):
    return " ".join(f'<a href="{BASE}/{c}">x</a>' for c in caminhos)


def test_semestre_fechado_vale_no_lugar_dos_meses():
    escolhidos = anp.escolher(
        pagina(
            "dsas/ca/ca-2026-01.zip",
            "dsan/2026/06-dados-abertos-precos-2026-06-diesel-gnv.csv",
            "dsan/2026/07-dados-abertos-precos-diesel-gnv.csv",
        )
    )
    assert sorted(escolhidos) == ["2026-07-diesel-gnv", "2026-s1"]


def test_nomes_diferentes_do_mesmo_tipo_de_arquivo():
    """A ANP muda o nome quase todo mês; em fevereiro de 2026 saiu até com erro de digitação."""
    escolhidos = anp.escolher(
        pagina(
            "dsan/2026/02-cados-abertos-preco-gasolina-etanol.csv",
            "dsan/2026/10-gasolina-etanol.csv",
            "dsan/2025/precos-gasolina-etanol-03.csv",
        )
    )
    assert sorted(escolhidos) == ["2025-03-gasolina-etanol", "2026-02-gasolina-etanol", "2026-10-gasolina-etanol"]


def test_ignora_gas_de_cozinha_e_periodo_antigo():
    assert anp.escolher(pagina("dsan/2026/10-glp.csv", "dsas/ca/ca-2022-01.zip", "dsas/glp/glp-2025-01.csv")) == {}


def test_le_acento_virgula_e_descarta_outro_combustivel():
    linha = 'SE;SP;SÃO PAULO;"POSTO; LTDA"; 00.000.000/0001-00;RUA;1;;B;0;{};02/01/2023;5,99;;R$ / litro;BRANCA'
    texto = "\r\n".join([CABECALHO, linha.format("GASOLINA"), linha.format("GNV"), ";" * 15])
    df = anp.ler(texto.encode("utf-8-sig"))
    assert list(df["produto"]) == ["GASOLINA", ""]
    assert df.iloc[0][["municipio", "preco"]].tolist() == ["SÃO PAULO", "5,99"]


def test_coluna_que_some_para_a_leitura():
    with pytest.raises(anp.ArquivoInesperado, match="Bandeira"):
        anp.ler(CABECALHO.replace(";Bandeira", "").encode())


def test_pacote_com_dois_arquivos_para_a_leitura():
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w") as z:
        z.writestr("a.csv", "x")
        z.writestr("b.csv", "y")
    with pytest.raises(anp.ArquivoInesperado, match="tem 2"):
        anp.abrir(memoria.getvalue())


def test_planilha_oficial_com_cabecalho_deslocado():
    livro = openpyxl.Workbook()
    folha = livro.active
    folha.append(["AGÊNCIA NACIONAL DO PETRÓLEO"])
    folha.append([])
    folha.append(
        ["DATA INICIAL", "DATA FINAL", "ESTADO", "MUNICÍPIO", "PRODUTO", "NÚMERO DE POSTOS PESQUISADOS", "PREÇO MÉDIO REVENDA"]
    )
    folha.append(["2026-01-04", "2026-01-10", "PARÁ", "BELÉM", "ÓLEO DIESEL S10", 3, 6.5])
    folha.append(["2026-01-04", "2026-01-10", "PARÁ", "BELÉM", "GLP", 3, 100])
    memoria = io.BytesIO()
    livro.save(memoria)
    df = oficial.ler(memoria.getvalue())
    assert df[["uf", "municipio", "produto", "postos", "media"]].values.tolist() == [["PA", "BELEM", "DIESEL S10", 3, 6.5]]


def test_todos_os_estados_tem_sigla():
    assert len(oficial.ESTADOS) == 27 == len(set(oficial.ESTADOS.values()))
