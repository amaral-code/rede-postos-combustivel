# Respostas

Amostra: uma em cada quinze cidades. **Não cite estes números**: servem ao CI. Não edite à mão: regere com `python responder.py --amostra`.

## Qualidade dos dados

Linhas que cada checagem encontrou. De q01 a q05, qualquer valor acima de zero para a carga.

| checagem | linhas |
|---|---|
| `q01_unidade` | 0 |
| `q02_preco_impossivel` | 0 |
| `q03_cnpj_invalido` | 0 |
| `q04_semana_faltando` | 0 |
| `q05_produto_faltando` | 0 |
| `q06_linha_vazia` | 0 |
| `q07_posto_repetido_na_semana` | 0 |
| `q08_longe_da_media_da_cidade` | 143 |
| `q09_cnpj_em_duas_cidades` | 0 |
| `q10_semana_com_pouca_coleta` | 6 |

## 01 cobertura

Pergunta: quantos postos a pesquisa cobre em cada ano, e com que frequência volta ao mesmo posto? Por que importa: a lista só pode ser refeita com o que foi pesquisado. O posto é visto em parte das semanas. Técnica: agregação em dois níveis, com mediana das semanas por posto.

[SQL](consultas/01_cobertura.sql)

| ano | combustível | cidades | postos | preços | semanas por posto (mediana) |
|---|---|---|---|---|---|
| 2023 | DIESEL S10 | 32 | 608 | 12.936 | 17 |
| 2023 | ETANOL | 32 | 647 | 14.765 | 19 |
| 2023 | GASOLINA | 32 | 760 | 17.314 | 19 |
| 2024 | DIESEL S10 | 32 | 615 | 12.420 | 17 |
| 2024 | ETANOL | 32 | 697 | 14.304 | 17 |
| 2024 | GASOLINA | 32 | 796 | 16.830 | 18 |
| 2025 | DIESEL S10 | 31 | 459 | 11.026 | 21 |
| 2025 | ETANOL | 31 | 540 | 13.526 | 25 |
| 2025 | GASOLINA | 31 | 601 | 15.828 | 27 |
| 2026 | DIESEL S10 | 31 | 509 | 11.031 | 19 |
| 2026 | ETANOL | 31 | 583 | 13.438 | 23 |
| 2026 | GASOLINA | 31 | 638 | 15.624 | 26 |

## 02 dispersao

Pergunta: quanto o preço varia na mesma cidade e na mesma semana? Por que importa: sem diferença entre postos, não há o que escolher. Técnica: quantis dentro de cada cidade e semana, e a mediana deles por ano. O arredondamento em duas etapas evita que 17,5 vire 17 num sistema e 18 em outro.

[SQL](consultas/02_dispersao.sql)

| ano | combustível | cidades e semanas | do mais barato ao mais caro, centavos | metade do meio, centavos | amplitude, % do preço |
|---|---|---|---|---|---|
| 2023 | DIESEL S10 | 627 | 80 | 27 | 13,3 |
| 2023 | ETANOL | 844 | 52 | 19 | 14,4 |
| 2023 | GASOLINA | 1112 | 54 | 19 | 10,0 |
| 2024 | DIESEL S10 | 671 | 61 | 25 | 10,1 |
| 2024 | ETANOL | 910 | 50 | 18 | 12,9 |
| 2024 | GASOLINA | 1225 | 53 | 16 | 9,0 |
| 2025 | DIESEL S10 | 541 | 65 | 25 | 10,6 |
| 2025 | ETANOL | 911 | 50 | 20 | 11,7 |
| 2025 | GASOLINA | 1116 | 45 | 18 | 7,4 |
| 2026 | DIESEL S10 | 556 | 80 | 30 | 11,2 |
| 2026 | ETANOL | 920 | 57 | 20 | 12,3 |
| 2026 | GASOLINA | 1084 | 49 | 15 | 7,3 |

## 03 bandeira

Pergunta: posto sem bandeira é mais barato? Quanto? Por que importa: "credencie bandeira branca" é a regra mais simples possível, e não precisa de pesquisa. Técnica: diferença para a média da mesma cidade e semana, com agregação condicional.

[SQL](consultas/03_bandeira.sql)

| combustível | bandeira branca, centavos | com bandeira, centavos | % das brancas entre as 25% mais baratas | % das brancas entre as 25% mais caras |
|---|---|---|---|---|
| DIESEL S10 | -9,9 | 3,7 | 53,4 | 9,4 |
| ETANOL | -11,2 | 4,6 | 65,0 | 4,1 |
| GASOLINA | -12,1 | 4,5 | 66,3 | 5,0 |

## 04 continua barato

Pergunta: quem está entre os 25% mais baratos hoje ainda está lá semanas depois? Por que importa: se a posição mudasse toda semana, uma lista fixa não serviria para nada. Técnica: autojunção com intervalo exato de semanas. Ao acaso, seriam cerca de 25%.

[SQL](consultas/04_continua_barato.sql)

| combustível | semanas depois | pares | % ainda entre os 25% mais baratos | % que passou para a metade mais cara |
|---|---|---|---|---|
| DIESEL S10 | 1 | 10.115 | 86,7 | 3,9 |
| DIESEL S10 | 4 | 9652 | 79,1 | 7,6 |
| DIESEL S10 | 13 | 8369 | 71,9 | 12,3 |
| DIESEL S10 | 26 | 7060 | 69,4 | 14,4 |
| DIESEL S10 | 52 | 5332 | 67,6 | 15,3 |
| ETANOL | 1 | 15.794 | 86,5 | 3,9 |
| ETANOL | 4 | 15.057 | 80,4 | 7,1 |
| ETANOL | 13 | 13.189 | 75,9 | 9,7 |
| ETANOL | 26 | 11.251 | 73,4 | 11,0 |
| ETANOL | 52 | 8578 | 72,7 | 12,8 |
| GASOLINA | 1 | 21.284 | 88,4 | 3,2 |
| GASOLINA | 4 | 20.307 | 83,2 | 5,3 |
| GASOLINA | 13 | 17.874 | 77,7 | 8,3 |
| GASOLINA | 26 | 15.060 | 76,4 | 9,1 |
| GASOLINA | 52 | 11.395 | 74,5 | 10,5 |

## 05 um posto para todos

Pergunta: o posto barato no diesel também é barato na gasolina e no etanol? Por que importa: uma frota com caminhões e carros quer uma lista só. Técnica: junção do mesmo posto na mesma semana, com correlação e probabilidade condicional.

[SQL](consultas/05_um_posto_para_todos.sql)

| par | postos e semanas | correlação | % barato no segundo, se barato no primeiro |
|---|---|---|---|
| DIESEL S10 e ETANOL | 25.315 | 0,43 | 69,7 |
| DIESEL S10 e GASOLINA | 28.886 | 0,47 | 72,6 |
| ETANOL e GASOLINA | 45.009 | 0,71 | 80,0 |

## 06 choque de 2026

Pergunta: quando o diesel disparou, em março de 2026, a lista feita antes continuou servindo? Valia refazê-la com os preços do choque? Por que importa: é o teste mais duro. No choque, cada posto repassa o aumento no seu ritmo. Técnica: duas listas fixas, uma pela média de dezembro a fevereiro e outra só pelas três semanas do choque, seguidas nas mesmas cidades.

[SQL](consultas/06_choque_de_2026.sql)

| semana | cidades | preço médio | lista de antes, centavos | lista refeita no choque, centavos |
|---|---|---|---|---|
| 2026-02-15 | 5 | 6,35 | 25,0 |  |
| 2026-02-22 | 5 | 6,32 | 22,8 |  |
| 2026-03-01 | 5 | 6,36 | 21,7 |  |
| 2026-03-08 | 5 | 6,92 | 20,4 |  |
| 2026-03-15 | 5 | 7,36 | 9,1 |  |
| 2026-03-22 | 5 | 7,65 | 5,1 |  |
| 2026-03-29 | 5 | 7,66 | 4,0 | 15,6 |
| 2026-04-05 | 5 | 7,62 | 7,2 | 12,4 |
| 2026-04-12 | 5 | 7,58 | 12,7 | 9,9 |
| 2026-04-19 | 5 | 7,5 | 11,5 | 14,1 |
| 2026-04-26 | 5 | 7,39 | 11,5 | 12,2 |
| 2026-05-03 | 5 | 7,33 | 9,3 | 9,9 |
| 2026-05-10 | 5 | 7,32 | 6,4 | 7,3 |
| 2026-05-17 | 5 | 7,28 | 10,8 | 10,0 |
| 2026-05-24 | 5 | 7,25 | 6,4 | 7,3 |
| 2026-05-31 | 5 | 7,25 | 15,9 | 12,5 |
| 2026-06-07 | 5 | 7,22 | 15,7 | 14,6 |
| 2026-06-14 | 5 | 7,2 | 15,7 | 12,7 |
| 2026-06-21 | 5 | 7,18 | 18,7 | 11,6 |
| 2026-06-28 | 5 | 7,14 | 18,2 | 14,7 |

## 07 cidades

Pergunta: nas maiores praças, quanto separa o posto barato do posto médio no diesel S10? Por que importa: a economia possível muda muito de uma cidade para outra. Técnica: ranking por número de postos pesquisados e média só dos 25% mais baratos, desde 2025.

[SQL](consultas/07_cidades.sql)

| cidade | postos | preço médio | 25% mais baratos, centavos abaixo da média | % do preço |
|---|---|---|---|---|
| SP-GUARULHOS | 74 | 6,55 | 27,4 | 4,2 |
| AM-MANAUS | 65 | 6,84 | 3,7 | 0,5 |
| SP-SANTO ANDRE | 48 | 6,7 | 25,3 | 3,8 |
| SP-SAO JOSE DO RIO PRETO | 35 | 6,46 | 22,7 | 3,5 |
| CE-CAUCAIA | 32 | 6,47 | 15,3 | 2,4 |
| SP-SAO BERNARDO DO CAMPO | 24 | 6,82 | 36,2 | 5,3 |
| PR-FOZ DO IGUACU | 23 | 6,69 | 24,3 | 3,6 |
| SP-BRAGANCA PAULISTA | 20 | 6,85 | 37,0 | 5,4 |
| RS-PELOTAS | 19 | 6,72 | 17,5 | 2,6 |
| SP-VALINHOS | 18 | 6,71 | 21,2 | 3,2 |
| RJ-ITABORAI | 17 | 6,5 | 25,4 | 3,9 |
| RS-VIAMAO | 16 | 6,21 | 15,3 | 2,5 |
| GO-TRINDADE | 14 | 6,47 | 7,3 | 1,1 |
| SC-BLUMENAU | 14 | 7,06 | 34,8 | 4,9 |
| BA-IRECE | 13 | 7,71 | 19,4 | 2,5 |

## 08 postos que somem

Pergunta: os postos escolhidos somem da pesquisa mais do que os outros? Por que importa: a economia só é medida em quem continua sendo pesquisado. Se o barato fechasse mais, o resultado seria otimista. Técnica: comparação do reaparecimento em 13 e em 52 semanas, por grupo, na escolha de quatro em quatro semanas.

[SQL](consultas/08_postos_que_somem.sql)

| combustível | grupo | escolhas | % visto de novo em 13 semanas | % visto de novo em 52 semanas |
|---|---|---|---|---|
| DIESEL S10 | na lista | 2500 | 78,5 | 87,8 |
| DIESEL S10 | fora da lista | 6743 | 81,8 | 90,0 |
| ETANOL | na lista | 3317 | 78,4 | 88,0 |
| ETANOL | fora da lista | 8935 | 82,8 | 91,3 |
| GASOLINA | na lista | 4385 | 81,7 | 90,3 |
| GASOLINA | fora da lista | 11.491 | 83,0 | 91,3 |

## 09 armadilhas

Pergunta: que defeitos da fonte mudariam o resultado de quem não os visse? Por que importa: nenhum deles dá erro na leitura. Técnica: uma contagem por defeito, reunidas com union all.

[SQL](consultas/09_armadilhas.sql)

| defeito | casos |
|---|---|
| linhas vazias no fim de um arquivo | 0 |
| posto com dois preços na mesma semana | 0 |
| preço a mais de 25% da média da cidade | 143 |
| posto com o CNPJ escrito de dois jeitos, com e sem pontuação | 533 |
| CNPJ em duas cidades | 0 |
| semanas com pouca coleta | 6 |
| postos que mudaram de VIBRA para VIBRA ENERGIA: mesma marca, outro nome | 157 |

## 10 conferencia anp

Pergunta: as médias por cidade e semana são as que a ANP publica? Por que importa: prova que a leitura, a semana de domingo a sábado e a conta estão certas. Técnica: junção com a planilha oficial, só até a última semana completa dos dois lados.

[SQL](consultas/10_conferencia_anp.sql)

| combustível | médias | sem par aqui | % com o mesmo número de postos | % iguais em até um centavo | maior diferença, centavos |
|---|---|---|---|---|---|
| DIESEL S10 | 4131 | 0 | 100,0 | 100,0 | 0,9 |
| ETANOL | 4137 | 0 | 100,0 | 100,0 | 0,9 |
| GASOLINA | 4144 | 0 | 100,0 | 100,0 | 0,9 |

## 11 que regra escolhe melhor

Pergunta: escolhendo os 25% mais baratos de cada cidade a cada quatro semanas, quantos centavos por litro cada regra economiza nas 13 semanas seguintes, contra a média da cidade? As regras foram comparadas em 2023 e 2024; 2025 e 2026 são a prova. O intervalo sorteia cidades.

[Código](rede.py)

| combustível | regra | 2023 e 2024 | 2025 e 2026 | intervalo de 95% | cidades |
|---|---|---|---|---|---|
| DIESEL S10 | só bandeira branca | 13,7 | 8,4 | 0,3 a 16,0 | 12 |
| DIESEL S10 | último preço | 20,4 | 19,0 | 13,6 a 24,3 | 12 |
| DIESEL S10 | média das últimas 13 semanas | 21,0 | 21,2 | 14,9 a 27,6 | 12 |
| DIESEL S10 | média, com desconto para poucos preços | 20,2 | 20,8 | 14,5 a 27,2 | 12 |
| DIESEL S10 | teto: os 25% mais baratos de cada semana | 24,3 | 23,7 | 18,5 a 28,4 | 12 |
| ETANOL | só bandeira branca | 11,2 | 14,1 | 10,9 a 17,0 | 14 |
| ETANOL | último preço | 13,6 | 16,1 | 12,7 a 19,2 | 14 |
| ETANOL | média das últimas 13 semanas | 14,8 | 16,5 | 13,0 a 19,5 | 14 |
| ETANOL | média, com desconto para poucos preços | 12,6 | 15,9 | 12,6 a 18,7 | 14 |
| ETANOL | teto: os 25% mais baratos de cada semana | 16,1 | 18,5 | 15,5 a 21,0 | 14 |
| GASOLINA | só bandeira branca | 13,9 | 10,2 | 6,6 a 13,8 | 18 |
| GASOLINA | último preço | 14,1 | 13,3 | 9,7 a 16,9 | 18 |
| GASOLINA | média das últimas 13 semanas | 15,3 | 14,0 | 10,2 a 18,0 | 18 |
| GASOLINA | média, com desconto para poucos preços | 14,6 | 13,7 | 10,0 a 17,5 | 18 |
| GASOLINA | teto: os 25% mais baratos de cada semana | 16,4 | 17,3 | 13,8 a 20,8 | 18 |

A média das 13 semanas contra as outras, na mesma cidade e na mesma data, em 2025 e 2026:

| combustível | média das 13 semanas | centavos a mais | intervalo de 95% |
|---|---|---|---|
| DIESEL S10 | contra só bandeira branca | 12,7 | 5,3 a 22,3 |
| ETANOL | contra só bandeira branca | 2,2 | 0,9 a 3,7 |
| GASOLINA | contra só bandeira branca | 3,8 | 2,0 a 5,8 |
| DIESEL S10 | contra último preço | 2,2 | -0,0 a 4,9 |
| ETANOL | contra último preço | 0,3 | -0,2 a 0,8 |
| GASOLINA | contra último preço | 0,7 | 0,2 a 1,3 |

## 12 o desconto da lista e o da bomba

Pergunta: quanto do desconto que a lista mostra no dia chega nas semanas seguintes? Escolher pelo menor preço também escolhe quem estava barato por acaso.

[Código](rede.py)

| combustível | regra | na lista | na bomba | % que some |
|---|---|---|---|---|
| DIESEL S10 | último preço | 27,2 | 19,4 | 28,7 |
| ETANOL | último preço | 18,2 | 14,0 | 23,0 |
| GASOLINA | último preço | 17,0 | 13,0 | 23,9 |
| DIESEL S10 | média das últimas 13 semanas | 25,5 | 20,3 | 20,6 |
| ETANOL | média das últimas 13 semanas | 17,6 | 15,0 | 14,7 |
| GASOLINA | média das últimas 13 semanas | 16,0 | 14,0 | 12,5 |

## 13 tamanho da rede

Pergunta: quanto se perde ao credenciar mais postos? Centavos por litro em 2025 e 2026.

[Código](rede.py)

| rede | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 10% mais baratos | 25,9 | 19,8 | 18,7 |
| 25% mais baratos | 21,2 | 16,5 | 14,0 |
| 50% mais baratos | 14,1 | 11,9 | 9,4 |
| 75% mais baratos | 8,3 | 6,6 | 5,1 |

## 14 de quanto em quanto tempo refazer

Pergunta: quanto a lista perde ao envelhecer? Centavos por litro, só com escolhas que têm um ano inteiro pela frente.

[Código](rede.py)

| semanas depois | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 1 a 4 | 21,8 | 15,0 | 14,9 |
| 5 a 13 | 19,6 | 14,4 | 14,2 |
| 14 a 26 | 20,5 | 13,4 | 14,2 |
| 27 a 39 | 19,0 | 13,0 | 14,1 |
| 40 a 52 | 17,3 | 13,2 | 13,5 |

Economia média de quem refaz a lista a cada tanto tempo:

| refazer a cada | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 4 semanas | 21,8 | 15,0 | 14,9 |
| 13 semanas | 20,3 | 14,6 | 14,5 |
| 26 semanas | 20,4 | 14,0 | 14,3 |
| 52 semanas | 19,3 | 13,6 | 14,1 |

## 15 valor e desvio

Pergunta: até quantos quilômetros a mais compensa rodar para usar a rede? Premissas: o caminhão abastece 300 litros e faz 2,5 km por litro; o carro, 40 litros e 10 km por litro. Conta só o combustível, ida e volta. O intervalo sorteia cidades, com o preço e as premissas fixos.

[Código](rede.py)

| veículo | combustível | centavos por litro | % do preço | R$ por abastecida | desvio que empata, km | de | até |
|---|---|---|---|---|---|---|---|
| caminhão | DIESEL S10 | 21,2 | 3,2 | 63,6 | 23,7 | 16,6 | 30,8 |
| carro a gasolina | GASOLINA | 14,0 | 2,2 | 5,6 | 8,8 | 6,4 | 11,3 |

E se o posto barato for longe? A mesma escolha, feita e medida só entre postos com os três primeiros números do CEP iguais, em cidades com duas ou mais regiões avaliadas. Centavos por litro em 2025 e 2026; o intervalo é o da mesma região:

| combustível | cidades | regiões | na cidade toda | na mesma região | intervalo de 95% |
|---|---|---|---|---|---|
| DIESEL S10 | 3 | 7 | 26,1 | 26,3 | 22,4 a 32,5 |
| ETANOL | 3 | 8 | 18,6 | 18,2 | 16,6 a 20,6 |
| GASOLINA | 3 | 8 | 22,7 | 22,1 | 18,8 a 24,9 |

## 16 por onde começar

Pergunta: dá para saber antes em que cidades a lista rende mais? As cidades são separadas em quatro grupos pelo desconto que a lista mostrava no dia; os centavos são os das 13 semanas seguintes, em 2025 e 2026.

[Código](rede.py)

| grupo | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 1. maior desconto | 32,9 | 21,2 | 25,1 |
| 2 | 23,1 | 17,6 | 19,7 |
| 3 | 16,0 | 14,6 | 12,1 |
| 4. menor desconto | 8,6 | 8,5 | 4,4 |

## 17 trimestre a trimestre

Pergunta: a economia no diesel S10 aguenta quando o preço dispara?

[Código](rede.py)

| trimestre | preço médio | centavos por litro | cidades |
|---|---|---|---|
| 2023 T1 | 6,21 | 22,3 | 10 |
| 2023 T2 | 5,48 | 25,3 | 10 |
| 2023 T3 | 5,6 | 16,6 | 11 |
| 2023 T4 | 6,17 | 19,0 | 11 |
| 2024 T1 | 6,02 | 22,8 | 11 |
| 2024 T2 | 6,02 | 23,7 | 10 |
| 2024 T3 | 6,11 | 21,9 | 10 |
| 2024 T4 | 6,13 | 19,9 | 10 |
| 2025 T1 | 6,4 | 16,4 | 10 |
| 2025 T2 | 6,28 | 19,0 | 10 |
| 2025 T3 | 6,19 | 19,3 | 10 |
| 2025 T4 | 6,24 | 19,3 | 10 |
| 2026 T1 | 6,59 | 17,1 | 9 |
| 2026 T2 | 7,24 | 20,0 | 11 |
| 2026 T3 | 7,07 | 22,2 | 10 |
| 2026 T4 | 7,32 | 21,3 | 10 |

## 18 e se as escolhas fossem outras

Pergunta: o resultado depende das escolhas do estudo? Diesel S10, 2025 e 2026. Muda uma por vez.

[Código](rede.py)

| escolha | centavos por litro | intervalo de 95% | cidades |
|---|---|---|---|
| como no texto | 21,2 | 14,9 a 27,6 | 12 |
| histórico de 4 semanas | 19,3 | 12,9 a 26,2 | 11 |
| histórico de 26 semanas | 20,6 | 14,7 a 26,8 | 14 |
| cidades com 5 postos ou mais na semana | 18,5 | 14,5 a 23,1 | 27 |
| cidades com 15 postos ou mais na semana | 14,8 | 3,0 a 26,2 | 3 |
| só postos vistos 3 vezes ou mais | 19,9 | 13,5 a 26,6 | 11 |
| economia contra o posto do meio, e não contra a média | 18,0 | 12,0 a 24,0 | 12 |
