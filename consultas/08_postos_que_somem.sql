-- Pergunta: os postos escolhidos somem da pesquisa mais do que os outros?
-- Por que importa: a economia só é medida em quem continua sendo pesquisado. Se o barato fechasse mais, o resultado seria otimista.
-- Técnica: comparação do reaparecimento em 13 e em 52 semanas, por grupo, na escolha de quatro em quatro semanas.
with grupo as (
    select data, cidade, produto, cnpj,
        percent_rank() over (partition by data, cidade, produto order by media) <= 0.25 as escolhido
    from candidato where data <= (select max(semana) - 364 from preco)
), depois as (
    select g.*, exists (select 1 from preco p where p.cidade = g.cidade and p.cnpj = g.cnpj and p.produto = g.produto
            and p.semana between g.data + 7 and g.data + 91) as em_13,
        exists (select 1 from preco p where p.cidade = g.cidade and p.cnpj = g.cnpj and p.produto = g.produto
            and p.semana between g.data + 7 and g.data + 364) as em_52
    from grupo g
)
select produto as combustível, case when escolhido then 'na lista' else 'fora da lista' end as grupo, count(*) as escolhas,
    round(100 * avg(em_13::int), 1) as "% visto de novo em 13 semanas", round(100 * avg(em_52::int), 1) as "% visto de novo em 52 semanas"
from depois group by all order by combustível, grupo desc;
