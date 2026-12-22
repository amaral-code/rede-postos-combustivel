-- Pergunta: quando o diesel disparou, em março de 2026, a lista feita antes continuou servindo? Valia refazê-la com os preços do choque?
-- Por que importa: é o teste mais duro. No choque, cada posto repassa o aumento no seu ritmo.
-- Técnica: duas listas fixas, uma pela média de dezembro a fevereiro e outra só pelas três semanas do choque, seguidas nas mesmas cidades.
with historico as (
    select if(semana <= date '2026-02-22', 'antes', 'choque') as lista, cidade, cnpj, round(avg(diferenca), 6) as media
    from comparavel
    where produto = 'DIESEL S10'
        and (semana between date '2025-12-07' and date '2026-02-22' or semana between date '2026-03-08' and date '2026-03-22')
    group by all
), escolhido as (
    select lista, cidade, cnpj from historico
    qualify percent_rank() over (partition by lista, cidade order by media) <= 0.25
        and count(*) over (partition by lista, cidade) >= 12
), por_cidade as (
    select lista, semana, cidade, avg(media_cidade) as preco, -avg(diferenca) as economia
    from comparavel join escolhido using (cidade, cnpj)
    where produto = 'DIESEL S10' and semana between date '2026-02-15' and date '2026-06-28'
    group by all
), junto as (
    select a.semana, a.preco, a.economia as antes, c.economia as choque
    from por_cidade a join por_cidade c on c.cidade = a.cidade and c.semana = a.semana and a.lista = 'antes' and c.lista = 'choque'
)
select semana, count(*) as cidades, round(avg(preco), 2) as "preço médio",
    round(100 * avg(antes), 1) as "lista de antes, centavos",
    round(100 * avg(choque) filter (semana > date '2026-03-22'), 1) as "lista refeita no choque, centavos"
from junto group by semana order by semana;
