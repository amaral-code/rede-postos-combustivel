[English](README.en.md)

[![CI](https://github.com/amaral-code/rede-postos-combustivel/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/rede-postos-combustivel/actions/workflows/ci.yml)

# Que postos uma frota deve credenciar?

> **Resposta curta:** credencie os 25% com menor preço médio nas últimas 13 semanas. Isso economiza **20
> centavos por litro de diesel**, ou 18,6 contra o posto do meio. Refazer a lista uma vez por ano basta.

Empresa com caminhões ou carros costuma ter uma lista de postos onde o motorista pode
abastecer. Este projeto usa 2,5 milhões de preços da ANP (17.408 postos em 464 cidades, de
julho de 2022 a novembro de 2026) para responder **como escolher essa lista, de quanto em
quanto tempo refazê-la e até que desvio ela compensa**.

![Idade da lista](figuras/1-idade-da-lista.png)

## Como explicar em 1 minuto

1. **Problema:** na mesma cidade e na mesma semana, o litro do diesel S10 varia uns 65
   centavos de um posto para outro. A frota precisa escolher hoje quem será barato amanhã.
2. **Decisão:** credenciar os 25% com menor preço médio nas últimas 13 semanas e refazer a
   lista uma ou duas vezes por ano. Isso economiza 20 centavos por litro de diesel, ou 3%.
3. **Engenharia:** download da ANP com registro de versão, parquet e DuckDB, com cinco
   checagens que param a carga, dez consultas em SQL e regras testadas só em semanas
   posteriores à escolha.
4. **Prova:** 61 testes, com preços escritos à mão, erros plantados e contas refeitas em
   pandas. Das 169.646 médias por cidade que a ANP publica desde 2024, 99,9% são iguais às
   daqui em até um centavo.
5. **O que deu errado:** as respostas mudavam um pouco a cada execução. A soma em ponto
   flutuante, feita em paralelo, desempatava postos de formas diferentes. Hoje a soma é em
   decimal exato, e um teste compara uma e quatro threads.

## O que os dados mostram

- **Posto barato continua barato.** Dos que estão entre os 25% mais baratos em diesel, 67%
  ainda estão lá três meses depois, e 63% depois de um ano. Ao acaso seriam uns 25%.
- **Refazer a lista toda hora rende pouco.** Quem refaz a cada 13 semanas economiza 18,4
  centavos; uma vez por ano, 17,1.
- **Bandeira branca é um critério fraco.** Rende 7,6 centavos no diesel, menos da metade da
  lista por preço. Das brancas, 14% estão entre os postos mais caros da cidade.
- **O desconto da lista não chega inteiro à bomba.** Escolher pelo último preço promete 23,5
  centavos e entrega 17,8. Parte dos postos estava barata por acaso naquele dia.
- **Num choque de preço, é melhor não mexer.** Em março de 2026 o diesel subiu R$ 1,40 em três
  semanas, e a economia da lista caiu de 25 para 5 centavos. Em um mês e meio ela voltou a 18.
  A lista refeita com os preços do choque ganhou por duas semanas e depois ficou em 7.

![Choque](figuras/3-choque.png)

## A decisão

**Que regra usar.** Centavos por litro abaixo da média da cidade, nas 13 semanas seguintes à
escolha. As regras foram comparadas em 2023 e 2024; 2025 e 2026 são a prova.

| Regra, diesel S10 | 2023 e 2024 | 2025 e 2026 | Intervalo de 95% |
|---|---|---|---|
| Só bandeira branca | 9,3 | 7,6 | 5,9 a 9,6 |
| Último preço visto | 17,6 | 19,4 | 17,7 a 21,2 |
| **Média das últimas 13 semanas** | 18,3 | **20,1** | 18,4 a 22,0 |
| Teto: saber todos os preços toda semana | 20,4 | 23,4 | 21,9 a 25,1 |

A média ganha do último preço por só 0,7 centavo (0,4 a 1,1). Se for mais fácil usar o último
preço, perde-se pouco. Na gasolina a lista rende 15,4 centavos, e no etanol, 16,2.

**Por onde começar.** A cidade pesa mais do que a regra, e dá para saber antes. No quarto das
cidades em que a lista mostrava mais desconto, a economia seguinte foi de 32 centavos. No
último quarto, de 9.

![Cidades](figuras/4-cidades.png)

**Até onde desviar.** Contando só o combustível, ida e volta:

| Veículo | Economia por abastecida | Desvio que empata |
|---|---|---|
| Caminhão: 300 litros, 2,5 km por litro | R$ 60 | 23 km |
| Carro: 40 litros, 10 km por litro | R$ 6 | 10 km |

- **Não é preciso atravessar a cidade.** Escolhendo só entre postos com o mesmo começo de CEP, a economia no
  diesel vai de 22,2 para 20,3 centavos. Isso vale para as 11 cidades grandes em que dá para comparar.
- **São premissas de consumo, não medidas.** O tempo do motorista não está na conta e
  encurta o desvio que compensa.
- **Rede menor economiza mais e atende pior.** Com 10% dos postos, são 24 centavos; com
  metade deles, 13,5.
- **Os postos muito caros ajudam a conta.** Eles puxam a média da cidade para cima. Contra o posto
  do meio, e não contra a média, a economia no diesel é de 18,6 centavos.
- **É preço de bomba.** Uma frota grande negocia, e o desconto dela não aparece aqui.

## Arquitetura

```mermaid
flowchart LR
    A[ANP<br/>preço por posto] -->|endereços lidos<br/>da página| B[dados/bruto<br/>parquet, tudo texto]
    B --> C[pouso<br/>conversão estrita]
    C --> D[(preco<br/>posto e semana,<br/>diferença para a cidade)]
    D --> E{5 checagens<br/>que param a carga}
    E --> F[10 consultas]
    E --> G[escolha com o passado,<br/>medida no futuro]
    P[ANP<br/>médias por cidade] --> F
    F --> H[RESPOSTAS.md]
    G --> H
```

## Técnicas

| Técnica | Onde |
| --- | --- |
| Teste no tempo: escolha a cada quatro semanas e medida só depois | [rede.py](rede.py) |
| Soma em decimal exato para o resultado não variar entre execuções | [camadas/20_preco.sql](camadas/20_preco.sql) |
| Autojunção com intervalo exato de semanas | [consultas/04](consultas/04_continua_barato.sql) |
| Duas listas fixas seguidas nas mesmas cidades durante um choque | [consultas/06](consultas/06_choque_de_2026.sql) |
| Verificação de quem some da pesquisa | [consultas/08](consultas/08_postos_que_somem.sql) |
| Intervalo que sorteia cidades, não semanas | [rede.py](rede.py) |

## Qualidade dos dados

- **Uma semana inteira falta no arquivo aberto.** A de 18/09/2022 tem 5.016 postos de diesel
  S10 na planilha nacional da ANP e nenhum no arquivo por posto. A análise começa em 2023.
- **CNPJ escrito de dois jeitos.** O arquivo do segundo semestre de 2025 vem sem pontuação.
  Sem tratar isso, 7.770 postos virariam dois cada um, e o histórico deles se perderia.
- **Linhas vazias.** O arquivo do primeiro semestre de 2025 termina com 9.114 delas.
- **Nome de arquivo sem padrão.** Muda quase todo mês, e um deles saiu como "cados-abertos".
  Os endereços são lidos da página da ANP.
- **A pesquisa é uma amostra.** O posto típico é visto em 15 a 20 semanas por ano no diesel.
  Os escolhidos não somem dela muito mais que os outros: 88,6% reaparecem em um ano, contra
  89,6%.

## Como rodar

Precisa de Python 3.13. Os dados tratados ocupam 12 MB.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt   # Windows: .venv/Scripts/pip
python extrair/anp.py                       # baixa 140 MB da ANP (~30 s)
python extrair/oficial.py                   # médias da ANP, para conferir
python banco.py                             # monta e confere
pytest -q                                   # 61 testes
python responder.py                         # regera RESPOSTAS.md
python figuras.py                           # regera os gráficos
```

Sem baixar nada, `python responder.py --amostra` usa a amostra do repositório, com uma em
cada quinze cidades. É o que o CI faz.

A ANP pode regravar os arquivos. A versão usada aqui está em
[dados/versoes.csv](dados/versoes.csv).

Uma vez por mês, o [GitHub Actions](.github/workflows/fonte.yml) baixa a série completa e roda
as checagens, para avisar se a fonte mudar de formato.

## Estrutura

```
extrair/     download dos preços e das médias da ANP, e a amostra
camadas/     leitura, preço por posto e semana, conferência
qualidade/   10 checagens, 5 delas param a carga
consultas/   10 perguntas, uma por arquivo
rede.py      escolha dos postos, comparação das regras e valor
tests/       preços à mão, erros plantados e conferência em pandas
docs/        decisões, conclusões e perguntas de entrevista
```

## Fonte

ANP, [série histórica de preços de combustíveis](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)
e [médias do levantamento de preços](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/serie-historica-do-levantamento-de-precos).
O projeto não cita postos pelo nome.

## Treino

[docs/perguntas-de-entrevista.md](docs/perguntas-de-entrevista.md) tem as perguntas que
este projeto costuma gerar, com resposta.
