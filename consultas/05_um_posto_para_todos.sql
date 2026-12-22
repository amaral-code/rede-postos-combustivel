-- Pergunta: o posto barato no diesel também é barato na gasolina e no etanol?
-- Por que importa: uma frota com caminhões e carros quer uma lista só.
-- Técnica: junção do mesmo posto na mesma semana, com correlação e probabilidade condicional.
select a.produto || ' e ' || b.produto as par, count(*) as "postos e semanas",
    round(corr(a.diferenca, b.diferenca), 2) as correlação,
    round(100 * avg((b.posicao <= 0.25)::int) filter (a.posicao <= 0.25), 1) as "% barato no segundo, se barato no primeiro"
from comparavel a
join comparavel b on b.cidade = a.cidade and b.cnpj = a.cnpj and b.semana = a.semana and b.produto > a.produto
where a.semana >= date '2023-01-01'
group by a.produto, b.produto order by par;
