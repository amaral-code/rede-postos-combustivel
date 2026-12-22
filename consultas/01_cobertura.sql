-- Pergunta: quantos postos a pesquisa cobre em cada ano, e com que frequência volta ao mesmo posto?
-- Por que importa: a lista só pode ser refeita com o que foi pesquisado. O posto é visto em parte das semanas.
-- Técnica: agregação em dois níveis, com mediana das semanas por posto.
with posto as (
    select year(semana) as ano, produto, cidade, cnpj, count(*) as semanas
    from preco where year(semana) >= 2023
    group by all
)
select ano, produto as combustível, count(distinct cidade) as cidades, count(*) as postos,
    sum(semanas)::bigint as preços, median(semanas)::int as "semanas por posto (mediana)"
from posto group by all order by ano, combustível;
