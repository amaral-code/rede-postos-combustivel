-- Pergunta: nas maiores praças, quanto separa o posto barato do posto médio no diesel S10?
-- Por que importa: a economia possível muda muito de uma cidade para outra.
-- Técnica: ranking por número de postos pesquisados e média só dos 25% mais baratos, desde 2025.
with cidade as (
    select cidade, count(distinct cnpj) as postos, avg(media_cidade) as preco,
        -avg(diferenca) filter (posicao <= 0.25) as desconto
    from comparavel where produto = 'DIESEL S10' and semana >= date '2025-01-01'
    group by cidade
)
select cidade, postos, round(preco, 2) as "preço médio", round(100 * desconto, 1) as "25% mais baratos, centavos abaixo da média",
    round(100 * desconto / preco, 1) as "% do preço"
from cidade order by postos desc, cidade limit 15;
