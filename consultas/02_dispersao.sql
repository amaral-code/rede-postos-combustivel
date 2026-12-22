-- Pergunta: quanto o preço varia na mesma cidade e na mesma semana?
-- Por que importa: sem diferença entre postos, não há o que escolher.
-- Técnica: quantis dentro de cada cidade e semana, e a mediana deles por ano. O arredondamento em duas etapas evita que 17,5 vire 17 num sistema e 18 em outro.
with semana_cidade as (
    select year(semana) as ano, produto, max(media_cidade) as media, round(max(preco) - min(preco), 6) as amplitude,
        round(quantile_cont(preco, 0.75) - quantile_cont(preco, 0.25), 6) as miolo
    from comparavel where year(semana) >= 2023
    group by produto, cidade, semana
)
select ano, produto as combustível, count(*) as "cidades e semanas",
    round(round(100 * median(amplitude), 4), 0)::int as "do mais barato ao mais caro, centavos",
    round(round(100 * median(miolo), 4), 0)::int as "metade do meio, centavos",
    round(100 * median(amplitude / media), 1) as "amplitude, % do preço"
from semana_cidade group by all order by ano, combustível;
