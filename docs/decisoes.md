# Decisões

Cada escolha do projeto, o que ela evita e o que custa.

## 1. Economia contra a média da cidade na mesma semana

É o que a frota pagaria abastecendo em qualquer posto. Comparar na mesma semana tira da conta a
alta e a baixa do combustível, que atingem todos.

**Custo:** se os motoristas já procuram preço, a economia real é menor do que esta.

## 2. A escolha só usa o passado

A cada quatro semanas, a regra vê as 13 semanas até ali. A economia é medida da semana seguinte
em diante. Há um teste em que a ordem dos postos se inverte depois da escolha, e o resultado
precisa sair negativo.

## 3. Comparar em 2023 e 2024 e provar em 2025 e 2026

A média das 13 semanas foi a melhor no primeiro período, nos três combustíveis, e continuou
na frente no segundo.

**O que testei e não ajudou:** puxar para a média quem tem poucos preços. A ideia é boa no papel,
mas aqui rendeu 0,3 a 0,6 centavo a menos. Um motivo possível é que ela troca um posto muito barato, visto
poucas vezes, por outro só um pouco barato, visto muitas.

## 4. Cidades com pelo menos 8 postos na semana

Com menos, a média é quase o próprio posto e "25% mais baratos" vira um posto só. A escolha exige
também 12 postos no histórico.

**Custo:** no diesel, sobram 175 cidades em 2025 e 2026. Com o corte em 5 postos são 349, e a
economia vai de 20,1 para 18,3 centavos.

## 5. Cada cidade pesa igual

Não há dado público do volume da frota por cidade. Pesar por postos daria o resultado de São
Paulo com outro nome. Quem tem o volume deve refazer a conta com ele.

## 6. O intervalo sorteia cidades

As semanas da mesma cidade se parecem. Sortear semanas faria um posto barato por três anos valer
como dezenas de provas.

**O que ele não cobre:** a mudança de um ano para outro. Para isso há a tabela por trimestre.

## 7. Um teto que olha todos os postos

O teto é a economia de quem soubesse todos os preços toda semana. Na primeira versão, ele só
olhava os postos que já eram candidatos, e na gasolina ficou abaixo da regra, o que é impossível
para um teto. Agora ele olha todos, e um teste garante isso.

## 8. Soma em decimal

A média em ponto flutuante depende da ordem da soma, e a ordem muda em paralelo. A diferença
fica nas últimas casas decimais, mas bastava para trocar um posto empatado no limite dos 25%. O
teste das respostas da amostra acusou.

## 9. O menor preço da semana

Dez postos aparecem duas vezes na mesma semana. Vale o menor preço. São tão poucos que a
escolha não muda nada.

## 10. Preços distantes ficam

6.623 preços estão a mais de 25% da média da cidade, quase todos para cima. Desses, 95% são de
postos que aparecem assim quatro vezes ou mais: são preços altos de verdade, e não erro de digitação.

**Custo:** eles puxam a média para cima e aumentam a economia. Contra a mediana, que não se mexe
com eles, a economia no diesel cai de 20,1 para 18,6 centavos.

## 11. Sem nome de posto

Preço alto não é irregularidade. O projeto mostra cidades e regras, e não aponta ninguém.

## 12. Região pelo começo do CEP

A pesquisa não traz coordenadas. Os três primeiros números do CEP separam regiões dentro das cidades
grandes, sem depender de serviço externo de mapas.

**Custo:** a região tem menos postos, então essa conta aceita 5 postos por semana e 8 candidatos, em vez
de 8 e 12. A comparação com a cidade toda usa os mesmos mínimos e as mesmas cidades.
