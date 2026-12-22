-- Pergunta: quanto o preço varia na mesma cidade e na mesma semana?
-- Por que importa: sem diferença entre postos, não há o que escolher.
-- Técnica: quantis dentro de cada cidade e semana, e a mediana deles por ano.
with semana_cidade as (
    select year(semana) as ano, produto, max(media_cidade) as media, max(preco) - min(preco) as amplitude,
        quantile_cont(preco, 0.75) - quantile_cont(preco, 0.25) as miolo
    from comparavel where year(semana) >= 2023
    group by produto, cidade, semana
)
select ano, produto as combustível, count(*) as "cidades e semanas",
    round(100 * median(amplitude), 0)::int as "do mais barato ao mais caro, centavos",
    round(100 * median(miolo), 0)::int as "metade do meio, centavos",
    round(100 * median(amplitude / media), 1) as "amplitude, % do preço"
from semana_cidade group by all order by ano, combustível;
