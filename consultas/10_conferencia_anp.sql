-- Pergunta: as médias por cidade e semana são as que a ANP publica?
-- Por que importa: prova que a leitura, a semana de domingo a sábado e a conta estão certas.
-- Técnica: junção com a planilha oficial, só até a última semana completa dos dois lados.
with aqui as (
    select distinct cidade, produto, semana, media_cidade, postos from preco
), junto as (
    select o.produto, o.media, a.media_cidade, o.postos as postos_anp, a.postos
    from oficial o left join aqui a on a.cidade = o.uf || '-' || o.municipio and a.produto = o.produto and a.semana = o.semana
    where o.semana < (select max(semana) from preco)
        and o.uf || '-' || o.municipio in (select cidade from preco)
)
select produto as combustível, count(*) as médias, count(*) filter (media_cidade is null) as "sem par aqui",
    round(100 * avg((postos_anp = postos)::int), 2) as "% com o mesmo número de postos",
    round(100 * avg((abs(media - media_cidade) <= 0.011)::int), 2) as "% iguais em até um centavo",
    round(100 * max(abs(media - media_cidade)), 1) as "maior diferença, centavos"
from junto group by all order by combustível;
