-- Pergunta: posto sem bandeira é mais barato? Quanto?
-- Por que importa: "credencie bandeira branca" é a regra mais simples possível, e não precisa de pesquisa.
-- Técnica: diferença para a média da mesma cidade e semana, com agregação condicional.
select produto as combustível,
    round(100 * avg(diferenca) filter (branca), 1) as "bandeira branca, centavos",
    round(100 * avg(diferenca) filter (not branca), 1) as "com bandeira, centavos",
    round(100 * avg((posicao <= 0.25)::int) filter (branca), 1) as "% das brancas entre as 25% mais baratas",
    round(100 * avg((posicao >= 0.75)::int) filter (branca), 1) as "% das brancas entre as 25% mais caras"
from comparavel where year(semana) >= 2023
group by all order by combustível;
