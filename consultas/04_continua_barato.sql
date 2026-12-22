-- Pergunta: quem está entre os 25% mais baratos hoje ainda está lá semanas depois?
-- Por que importa: se a posição mudasse toda semana, uma lista fixa não serviria para nada.
-- Técnica: autojunção com intervalo exato de semanas. Ao acaso, seriam cerca de 25%.
select a.produto as combustível, (b.semana - a.semana) // 7 as "semanas depois", count(*) as pares,
    round(100 * avg((b.posicao <= 0.25)::int), 1) as "% ainda entre os 25% mais baratos",
    round(100 * avg((b.posicao >= 0.5)::int), 1) as "% que passou para a metade mais cara"
from comparavel a
join comparavel b on b.cidade = a.cidade and b.cnpj = a.cnpj and b.produto = a.produto
    and b.semana in (a.semana + 7, a.semana + 28, a.semana + 91, a.semana + 182, a.semana + 364)
where a.posicao <= 0.25 and a.semana >= date '2023-01-01'
group by all order by combustível, "semanas depois";
