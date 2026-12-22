# Respostas

Série completa, na versão listada em [dados/versoes.csv](dados/versoes.csv). Não edite à mão: regere com `python responder.py`.

## Qualidade dos dados

Linhas que cada checagem encontrou. De q01 a q05, qualquer valor acima de zero para a carga.

| checagem | linhas |
|---|---|
| `q01_unidade` | 0 |
| `q02_preco_impossivel` | 0 |
| `q03_cnpj_invalido` | 0 |
| `q04_semana_faltando` | 0 |
| `q05_produto_faltando` | 0 |
| `q06_linha_vazia` | 9114 |
| `q07_posto_repetido_na_semana` | 10 |
| `q08_longe_da_media_da_cidade` | 6623 |
| `q09_cnpj_em_duas_cidades` | 11 |
| `q10_semana_com_pouca_coleta` | 7 |

## 01 cobertura

Pergunta: quantos postos a pesquisa cobre em cada ano, e com que frequência volta ao mesmo posto? Por que importa: a lista só pode ser refeita com o que foi pesquisado. O posto é visto em parte das semanas. Técnica: agregação em dois níveis, com mediana das semanas por posto.

[SQL](consultas/01_cobertura.sql)

| ano | combustível | cidades | postos | preços | semanas por posto (mediana) |
|---|---|---|---|---|---|
| 2023 | DIESEL S10 | 460 | 8105 | 171.797 | 17 |
| 2023 | ETANOL | 457 | 8739 | 201.694 | 21 |
| 2023 | GASOLINA | 461 | 10.087 | 236.639 | 22 |
| 2024 | DIESEL S10 | 460 | 8552 | 163.783 | 15 |
| 2024 | ETANOL | 458 | 9556 | 194.470 | 17 |
| 2024 | GASOLINA | 460 | 10.943 | 229.621 | 18 |
| 2025 | DIESEL S10 | 418 | 6608 | 143.905 | 19 |
| 2025 | ETANOL | 416 | 7595 | 177.005 | 22 |
| 2025 | GASOLINA | 419 | 8633 | 211.572 | 24 |
| 2026 | DIESEL S10 | 417 | 6607 | 144.969 | 20 |
| 2026 | ETANOL | 415 | 7464 | 176.206 | 23 |
| 2026 | GASOLINA | 417 | 8372 | 207.478 | 26 |

## 02 dispersao

Pergunta: quanto o preço varia na mesma cidade e na mesma semana? Por que importa: sem diferença entre postos, não há o que escolher. Técnica: quantis dentro de cada cidade e semana, e a mediana deles por ano. O arredondamento em duas etapas evita que 17,5 vire 17 num sistema e 18 em outro.

[SQL](consultas/02_dispersao.sql)

| ano | combustível | cidades e semanas | do mais barato ao mais caro, centavos | metade do meio, centavos | amplitude, % do preço |
|---|---|---|---|---|---|
| 2023 | DIESEL S10 | 8403 | 66 | 21 | 11,4 |
| 2023 | ETANOL | 11.385 | 45 | 15 | 11,6 |
| 2023 | GASOLINA | 15.386 | 40 | 11 | 7,3 |
| 2024 | DIESEL S10 | 8668 | 60 | 20 | 9,9 |
| 2024 | ETANOL | 11.872 | 44 | 15 | 11,0 |
| 2024 | GASOLINA | 16.090 | 40 | 11 | 6,7 |
| 2025 | DIESEL S10 | 7691 | 61 | 21 | 10,1 |
| 2025 | ETANOL | 10.393 | 48 | 18 | 10,9 |
| 2025 | GASOLINA | 14.451 | 40 | 12 | 6,3 |
| 2026 | DIESEL S10 | 7613 | 70 | 23 | 10,3 |
| 2026 | ETANOL | 10.333 | 52 | 20 | 12,1 |
| 2026 | GASOLINA | 14.101 | 43 | 13 | 6,6 |

## 03 bandeira

Pergunta: posto sem bandeira é mais barato? Quanto? Por que importa: "credencie bandeira branca" é a regra mais simples possível, e não precisa de pesquisa. Técnica: diferença para a média da mesma cidade e semana, com agregação condicional.

[SQL](consultas/03_bandeira.sql)

| combustível | bandeira branca, centavos | com bandeira, centavos | % das brancas entre as 25% mais baratas | % das brancas entre as 25% mais caras |
|---|---|---|---|---|
| DIESEL S10 | -7,9 | 4,3 | 49,8 | 13,9 |
| ETANOL | -9,0 | 4,9 | 59,4 | 7,3 |
| GASOLINA | -8,9 | 4,5 | 59,9 | 7,2 |

## 04 continua barato

Pergunta: quem está entre os 25% mais baratos hoje ainda está lá semanas depois? Por que importa: se a posição mudasse toda semana, uma lista fixa não serviria para nada. Técnica: autojunção com intervalo exato de semanas. Ao acaso, seriam cerca de 25%.

[SQL](consultas/04_continua_barato.sql)

| combustível | semanas depois | pares | % ainda entre os 25% mais baratos | % que passou para a metade mais cara |
|---|---|---|---|---|
| DIESEL S10 | 1 | 101.781 | 83,4 | 4,4 |
| DIESEL S10 | 4 | 95.524 | 74,5 | 9,3 |
| DIESEL S10 | 13 | 81.774 | 67,2 | 14,5 |
| DIESEL S10 | 26 | 67.405 | 65,3 | 15,9 |
| DIESEL S10 | 52 | 48.398 | 63,1 | 17,7 |
| ETANOL | 1 | 170.058 | 82,3 | 4,9 |
| ETANOL | 4 | 160.872 | 74,2 | 9,1 |
| ETANOL | 13 | 139.922 | 68,7 | 12,6 |
| ETANOL | 26 | 117.387 | 66,3 | 14,4 |
| ETANOL | 52 | 86.667 | 64,5 | 15,8 |
| GASOLINA | 1 | 239.381 | 83,3 | 4,9 |
| GASOLINA | 4 | 226.904 | 76,3 | 8,4 |
| GASOLINA | 13 | 197.879 | 71,4 | 11,3 |
| GASOLINA | 26 | 167.454 | 68,6 | 13,0 |
| GASOLINA | 52 | 124.242 | 66,5 | 14,4 |

## 05 um posto para todos

Pergunta: o posto barato no diesel também é barato na gasolina e no etanol? Por que importa: uma frota com caminhões e carros quer uma lista só. Técnica: junção do mesmo posto na mesma semana, com correlação e probabilidade condicional.

[SQL](consultas/05_um_posto_para_todos.sql)

| par | postos e semanas | correlação | % barato no segundo, se barato no primeiro |
|---|---|---|---|
| DIESEL S10 e ETANOL | 298.915 | 0,52 | 61,7 |
| DIESEL S10 e GASOLINA | 374.330 | 0,57 | 64,6 |
| ETANOL e GASOLINA | 568.482 | 0,76 | 75,0 |

## 06 choque de 2026

Pergunta: quando o diesel disparou, em março de 2026, a lista feita antes continuou servindo? Valia refazê-la com os preços do choque? Por que importa: é o teste mais duro. No choque, cada posto repassa o aumento no seu ritmo. Técnica: duas listas fixas, uma pela média de dezembro a fevereiro e outra só pelas três semanas do choque, seguidas nas mesmas cidades.

[SQL](consultas/06_choque_de_2026.sql)

| semana | cidades | preço médio | lista de antes, centavos | lista refeita no choque, centavos |
|---|---|---|---|---|
| 2026-02-15 | 64 | 6,1 | 23,6 |  |
| 2026-02-22 | 67 | 6,12 | 25,2 |  |
| 2026-03-01 | 70 | 6,15 | 22,0 |  |
| 2026-03-08 | 67 | 6,81 | 5,2 |  |
| 2026-03-15 | 71 | 7,31 | 8,0 |  |
| 2026-03-22 | 67 | 7,53 | 10,3 |  |
| 2026-03-29 | 59 | 7,54 | 11,5 | 15,7 |
| 2026-04-05 | 65 | 7,52 | 12,3 | 15,7 |
| 2026-04-12 | 63 | 7,49 | 14,4 | 11,7 |
| 2026-04-19 | 65 | 7,38 | 18,4 | 11,2 |
| 2026-04-26 | 66 | 7,25 | 16,8 | 10,4 |
| 2026-05-03 | 64 | 7,23 | 19,5 | 7,1 |
| 2026-05-10 | 63 | 7,19 | 18,0 | 8,4 |
| 2026-05-17 | 62 | 7,13 | 17,2 | 6,9 |
| 2026-05-24 | 64 | 7,16 | 21,7 | 9,0 |
| 2026-05-31 | 66 | 7,11 | 19,3 | 6,3 |
| 2026-06-07 | 67 | 7,1 | 18,6 | 8,3 |
| 2026-06-14 | 61 | 7,09 | 17,5 | 7,3 |
| 2026-06-21 | 63 | 7,06 | 19,3 | 7,6 |
| 2026-06-28 | 66 | 7,0 | 18,8 | 7,5 |

## 07 cidades

Pergunta: nas maiores praças, quanto separa o posto barato do posto médio no diesel S10? Por que importa: a economia possível muda muito de uma cidade para outra. Técnica: ranking por número de postos pesquisados e média só dos 25% mais baratos, desde 2025.

[SQL](consultas/07_cidades.sql)

| cidade | postos | preço médio | 25% mais baratos, centavos abaixo da média | % do preço |
|---|---|---|---|---|
| SP-SAO PAULO | 387 | 6,64 | 44,5 | 6,7 |
| CE-FORTALEZA | 151 | 6,36 | 17,2 | 2,7 |
| PR-CURITIBA | 135 | 6,54 | 20,8 | 3,2 |
| RJ-RIO DE JANEIRO | 131 | 6,53 | 28,7 | 4,4 |
| GO-GOIANIA | 112 | 6,54 | 31,0 | 4,7 |
| MA-SAO LUIS | 108 | 6,35 | 19,7 | 3,1 |
| SP-CAMPINAS | 97 | 6,68 | 40,9 | 6,1 |
| MG-BELO HORIZONTE | 81 | 6,35 | 16,3 | 2,6 |
| SP-GUARULHOS | 74 | 6,55 | 27,4 | 4,2 |
| PI-TERESINA | 73 | 6,68 | 20,4 | 3,1 |
| MG-UBERLANDIA | 66 | 6,36 | 15,7 | 2,5 |
| AM-MANAUS | 65 | 6,84 | 3,7 | 0,5 |
| DF-BRASILIA | 63 | 6,51 | 16,8 | 2,6 |
| RS-PORTO ALEGRE | 59 | 6,31 | 19,5 | 3,1 |
| PE-RECIFE | 53 | 6,29 | 12,3 | 2,0 |

## 08 postos que somem

Pergunta: os postos escolhidos somem da pesquisa mais do que os outros? Por que importa: a economia só é medida em quem continua sendo pesquisado. Se o barato fechasse mais, o resultado seria otimista. Técnica: comparação do reaparecimento em 13 e em 52 semanas, por grupo, na escolha de quatro em quatro semanas.

[SQL](consultas/08_postos_que_somem.sql)

| combustível | grupo | escolhas | % visto de novo em 13 semanas | % visto de novo em 52 semanas |
|---|---|---|---|---|
| DIESEL S10 | na lista | 34.638 | 80,4 | 88,6 |
| DIESEL S10 | fora da lista | 94.138 | 81,0 | 89,6 |
| ETANOL | na lista | 47.455 | 81,8 | 90,0 |
| ETANOL | fora da lista | 130.238 | 83,2 | 91,3 |
| GASOLINA | na lista | 60.080 | 82,5 | 90,3 |
| GASOLINA | fora da lista | 162.650 | 84,0 | 91,8 |

## 09 armadilhas

Pergunta: que defeitos da fonte mudariam o resultado de quem não os visse? Por que importa: nenhum deles dá erro na leitura. Técnica: uma contagem por defeito, reunidas com union all.

[SQL](consultas/09_armadilhas.sql)

| defeito | casos |
|---|---|
| linhas vazias no fim de um arquivo | 9114 |
| posto com dois preços na mesma semana | 10 |
| preço a mais de 25% da média da cidade | 6623 |
| posto com o CNPJ escrito de dois jeitos, com e sem pontuação | 7770 |
| CNPJ em duas cidades | 11 |
| semanas com pouca coleta | 7 |
| postos que mudaram de VIBRA para VIBRA ENERGIA: mesma marca, outro nome | 2349 |

## 10 conferencia anp

Pergunta: as médias por cidade e semana são as que a ANP publica? Por que importa: prova que a leitura, a semana de domingo a sábado e a conta estão certas. Técnica: junção com a planilha oficial, só até a última semana completa dos dois lados.

[SQL](consultas/10_conferencia_anp.sql)

| combustível | médias | sem par aqui | % com o mesmo número de postos | % iguais em até um centavo | maior diferença, centavos |
|---|---|---|---|---|---|
| DIESEL S10 | 56.553 | 1 | 99,77 | 99,93 | 6,7 |
| ETANOL | 56.145 | 0 | 99,83 | 99,91 | 4,4 |
| GASOLINA | 56.948 | 0 | 99,7 | 99,93 | 4,8 |

## 11 que regra escolhe melhor

Pergunta: escolhendo os 25% mais baratos de cada cidade a cada quatro semanas, quantos centavos por litro cada regra economiza nas 13 semanas seguintes, contra a média da cidade? As regras foram comparadas em 2023 e 2024; 2025 e 2026 são a prova. O intervalo sorteia cidades.

[Código](rede.py)

| combustível | regra | 2023 e 2024 | 2025 e 2026 | intervalo de 95% | cidades |
|---|---|---|---|---|---|
| DIESEL S10 | só bandeira branca | 9,3 | 7,6 | 5,9 a 9,6 | 173 |
| DIESEL S10 | último preço | 17,6 | 19,4 | 17,7 a 21,2 | 175 |
| DIESEL S10 | média das últimas 13 semanas | 18,3 | 20,1 | 18,4 a 22,0 | 175 |
| DIESEL S10 | média, com desconto para poucos preços | 17,7 | 19,5 | 17,8 a 21,4 | 175 |
| DIESEL S10 | teto: os 25% mais baratos de cada semana | 20,4 | 23,4 | 21,9 a 25,1 | 175 |
| ETANOL | só bandeira branca | 8,3 | 10,5 | 9,1 a 12,0 | 198 |
| ETANOL | último preço | 13,5 | 15,4 | 14,0 a 16,8 | 199 |
| ETANOL | média das últimas 13 semanas | 14,3 | 16,2 | 14,8 a 17,8 | 200 |
| ETANOL | média, com desconto para poucos preços | 13,9 | 15,9 | 14,5 a 17,3 | 200 |
| ETANOL | teto: os 25% mais baratos de cada semana | 15,4 | 17,5 | 16,2 a 18,9 | 200 |
| GASOLINA | só bandeira branca | 9,1 | 9,1 | 7,8 a 10,7 | 247 |
| GASOLINA | último preço | 13,7 | 14,5 | 13,1 a 16,2 | 250 |
| GASOLINA | média das últimas 13 semanas | 14,8 | 15,4 | 13,8 a 17,1 | 250 |
| GASOLINA | média, com desconto para poucos preços | 14,4 | 15,0 | 13,6 a 16,7 | 250 |
| GASOLINA | teto: os 25% mais baratos de cada semana | 14,9 | 16,2 | 14,8 a 17,8 | 250 |

A média das 13 semanas contra as outras, na mesma cidade e na mesma data, em 2025 e 2026:

| combustível | média das 13 semanas | centavos a mais | intervalo de 95% |
|---|---|---|---|
| DIESEL S10 | contra só bandeira branca | 12,6 | 11,0 a 14,3 |
| ETANOL | contra só bandeira branca | 5,7 | 4,8 a 6,7 |
| GASOLINA | contra só bandeira branca | 6,4 | 5,5 a 7,2 |
| DIESEL S10 | contra último preço | 0,7 | 0,4 a 1,1 |
| ETANOL | contra último preço | 0,8 | 0,5 a 1,0 |
| GASOLINA | contra último preço | 0,8 | 0,6 a 1,0 |

## 12 o desconto da lista e o da bomba

Pergunta: quanto do desconto que a lista mostra no dia chega nas semanas seguintes? Escolher pelo menor preço também escolhe quem estava barato por acaso.

[Código](rede.py)

| combustível | regra | na lista | na bomba | % que some |
|---|---|---|---|---|
| DIESEL S10 | último preço | 23,5 | 17,8 | 24,4 |
| ETANOL | último preço | 17,8 | 13,8 | 22,2 |
| GASOLINA | último preço | 17,0 | 13,6 | 19,7 |
| DIESEL S10 | média das últimas 13 semanas | 22,3 | 18,4 | 17,2 |
| ETANOL | média das últimas 13 semanas | 16,8 | 14,7 | 12,5 |
| GASOLINA | média das últimas 13 semanas | 16,1 | 14,6 | 9,0 |

## 13 tamanho da rede

Pergunta: quanto se perde ao credenciar mais postos? Centavos por litro em 2025 e 2026.

[Código](rede.py)

| rede | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 10% mais baratos | 24,3 | 20,3 | 19,9 |
| 25% mais baratos | 20,1 | 16,2 | 15,4 |
| 50% mais baratos | 13,5 | 10,8 | 9,8 |
| 75% mais baratos | 7,8 | 6,1 | 5,4 |

## 14 de quanto em quanto tempo refazer

Pergunta: quanto a lista perde ao envelhecer? Centavos por litro, só com escolhas que têm um ano inteiro pela frente.

[Código](rede.py)

| semanas depois | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 1 a 4 | 19,5 | 14,9 | 15,0 |
| 5 a 13 | 18,0 | 14,0 | 14,5 |
| 14 a 26 | 17,0 | 13,6 | 13,8 |
| 27 a 39 | 16,7 | 13,2 | 13,5 |
| 40 a 52 | 16,4 | 13,1 | 13,3 |

Economia média de quem refaz a lista a cada tanto tempo:

| refazer a cada | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 4 semanas | 19,5 | 14,9 | 15,0 |
| 13 semanas | 18,4 | 14,3 | 14,6 |
| 26 semanas | 17,7 | 14,0 | 14,2 |
| 52 semanas | 17,1 | 13,6 | 13,8 |

## 15 valor e desvio

Pergunta: até quantos quilômetros a mais compensa rodar para usar a rede? Premissas: o caminhão abastece 300 litros e faz 2,5 km por litro; o carro, 40 litros e 10 km por litro. Conta só o combustível, ida e volta. O intervalo sorteia cidades, com o preço e as premissas fixos.

[Código](rede.py)

| veículo | combustível | centavos por litro | % do preço | R$ por abastecida | desvio que empata, km | de | até |
|---|---|---|---|---|---|---|---|
| caminhão | DIESEL S10 | 20,1 | 3,0 | 60,4 | 22,6 | 20,7 | 24,7 |
| carro a gasolina | GASOLINA | 15,4 | 2,4 | 6,1 | 9,6 | 8,7 | 10,7 |

E se o posto barato for longe? A mesma escolha, feita e medida só entre postos com os três primeiros números do CEP iguais, em cidades com duas ou mais regiões avaliadas. Centavos por litro em 2025 e 2026; o intervalo é o da mesma região:

| combustível | cidades | regiões | na cidade toda | na mesma região | intervalo de 95% |
|---|---|---|---|---|---|
| DIESEL S10 | 11 | 44 | 22,2 | 20,3 | 15,4 a 25,4 |
| ETANOL | 21 | 98 | 13,9 | 11,8 | 8,7 a 15,2 |
| GASOLINA | 25 | 113 | 14,2 | 12,8 | 9,6 a 16,0 |

## 16 por onde começar

Pergunta: dá para saber antes em que cidades a lista rende mais? As cidades são separadas em quatro grupos pelo desconto que a lista mostrava no dia; os centavos são os das 13 semanas seguintes, em 2025 e 2026.

[Código](rede.py)

| grupo | DIESEL S10 | ETANOL | GASOLINA |
|---|---|---|---|
| 1. maior desconto | 32,2 | 29,5 | 32,6 |
| 2 | 20,3 | 17,5 | 16,2 |
| 3 | 15,4 | 12,1 | 9,3 |
| 4. menor desconto | 9,1 | 6,0 | 4,5 |

## 17 trimestre a trimestre

Pergunta: a economia no diesel S10 aguenta quando o preço dispara?

[Código](rede.py)

| trimestre | preço médio | centavos por litro | cidades |
|---|---|---|---|
| 2023 T1 | 6,16 | 19,6 | 142 |
| 2023 T2 | 5,45 | 20,9 | 152 |
| 2023 T3 | 5,57 | 13,8 | 153 |
| 2023 T4 | 6,13 | 16,5 | 158 |
| 2024 T1 | 5,95 | 19,7 | 156 |
| 2024 T2 | 5,96 | 21,2 | 165 |
| 2024 T3 | 6,03 | 17,6 | 167 |
| 2024 T4 | 6,06 | 18,1 | 173 |
| 2025 T1 | 6,35 | 18,1 | 162 |
| 2025 T2 | 6,18 | 21,1 | 138 |
| 2025 T3 | 6,09 | 21,5 | 134 |
| 2025 T4 | 6,08 | 19,7 | 134 |
| 2026 T1 | 6,49 | 16,5 | 141 |
| 2026 T2 | 7,22 | 18,5 | 144 |
| 2026 T3 | 7,01 | 20,2 | 147 |
| 2026 T4 | 7,29 | 19,4 | 144 |

## 18 e se as escolhas fossem outras

Pergunta: o resultado depende das escolhas do estudo? Diesel S10, 2025 e 2026. Muda uma por vez.

[Código](rede.py)

| escolha | centavos por litro | intervalo de 95% | cidades |
|---|---|---|---|
| como no texto | 20,1 | 18,4 a 22,0 | 175 |
| histórico de 4 semanas | 19,5 | 17,8 a 21,2 | 158 |
| histórico de 26 semanas | 19,7 | 18,0 a 21,4 | 196 |
| cidades com 5 postos ou mais na semana | 18,3 | 17,2 a 19,6 | 349 |
| cidades com 15 postos ou mais na semana | 18,9 | 15,2 a 22,4 | 34 |
| só postos vistos 3 vezes ou mais | 19,9 | 18,2 a 21,9 | 171 |
| economia contra o posto do meio, e não contra a média | 18,6 | 16,5 a 20,8 | 175 |
