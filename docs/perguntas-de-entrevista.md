# Perguntas de entrevista sobre este projeto

Cada resposta aponta onde dá para conferir.

## Negócio

**O que o gestor da frota deve fazer?**
Começar pelas cidades com maior diferença entre postos, credenciar os 25% mais baratos pela média
de 13 semanas e refazer a lista uma ou duas vezes por ano. Se o preço disparar, esperar o mercado
assentar antes de refazer.

**Quanto isso vale?**
20 centavos por litro de diesel, ou 3%. Numa frota de 100 mil litros por mês, R$ 20 mil por mês. É
contra abastecer em qualquer posto, então vale menos se os motoristas já procuram preço.

**Por que não credenciar só bandeira branca?**
Porque a bandeira diz pouco: 7,6 centavos contra 20,1. E uma em cada sete brancas está entre as mais
caras da cidade. Ver a [consulta 03](../consultas/03_bandeira.sql).

**Compensa atravessar a cidade para abastecer?**
Para um caminhão com 300 litros, até 23 km de ida e volta, só pelo combustível. Para um carro, 10 km.
O tempo do motorista encurta os dois.

## Método

**Como você sabe que não é sorte?**
A escolha usa só o passado, e a economia é medida depois. O desconto do dia da escolha não entra. E a
regra foi escolhida em 2023 e 2024 e confirmada em 2025 e 2026.

**E se os postos baratos fecharem e sumirem da pesquisa?**
Verifiquei. Dos escolhidos no diesel, 88,6% reaparecem em um ano, contra 89,6% dos outros. A
diferença é pequena demais para explicar o resultado. Ver a
[consulta 08](../consultas/08_postos_que_somem.sql).

**A média das 13 semanas é muito melhor que o último preço?**
Não. São 0,7 centavo, com intervalo de 0,4 a 1,1. É uma diferença real e pequena.

**Por que o intervalo sorteia cidades?**
Porque as semanas da mesma cidade repetem os mesmos postos. Contá-las como independentes deixaria
o intervalo estreito demais.

**O choque de 2026 prova que não se deve refazer a lista em crise?**
É um caso só. O mecanismo faz sentido: no meio do choque, barato é quem ainda não repassou. Mas eu
apresentaria como cuidado, não como lei.

## Engenharia

**Qual foi o erro mais difícil de achar?**
As respostas mudavam entre execuções. A soma em ponto flutuante depende da ordem, e em paralelo a
ordem muda. Isso trocava um posto empatado no limite da lista. Passei a somar em decimal. Ver
[camadas/20_preco.sql](../camadas/20_preco.sql).

**Que defeito da fonte mais atrapalharia?**
O CNPJ sem pontuação no segundo semestre de 2025. Nada dá erro, mas 7.770 postos viram dois, e o
histórico some justamente no período de prova.

**Como você sabe que leu tudo certo?**
Comparei com as médias por cidade que a ANP publica desde 2024: 99,9% das 169.646 são iguais em até um
centavo. É a mesma pesquisa, então prova a leitura e a conta, não a qualidade da coleta.

**Os dados têm algum buraco?**
Uma semana de setembro de 2022 falta no arquivo por posto, embora a ANP publique a média nacional
dela. A checagem de semana faltando achou. Como a análise começa em 2023, não afeta o resultado.

**O que você faria com mais tempo?**
Juntaria a localização dos postos, para trocar o desvio que empata por rotas de verdade, e as
autuações de qualidade da ANP.
