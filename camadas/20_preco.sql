-- Um preço por posto, combustível e semana, e a diferença dele para a média da cidade.
-- Se o posto aparece duas vezes na semana, vale o menor preço. Alguns poucos CNPJs mudam de
-- cidade: cada par de CNPJ e cidade é um posto.
-- `diferenca` é o que a frota paga a menos (negativo) ou a mais do que se abastecesse em qualquer um.
-- Fica em decimal de propósito: a soma de decimais é exata. Com ponto flutuante, a ordem da soma em
-- paralelo mudava o último dígito, desempatava postos de outro jeito e o resultado variava entre execuções.
create table preco as
with semanal as (
    select uf || '-' || municipio as cidade, cnpj, produto, semana, min(preco) as preco,
        arg_max(bandeira = 'BRANCA', dia) as branca,
        arg_max(regiao, dia) as regiao
    from coleta
    group by all
)
select
    cidade, cnpj, produto, semana, preco::double as preco, branca, regiao,
    avg(preco) over (partition by cidade, produto, semana) as media_cidade,
    median(preco) over (partition by cidade, produto, semana)::double as mediana_cidade,
    count(*) over (partition by cidade, produto, semana) as postos,
    (preco - avg(preco) over (partition by cidade, produto, semana))::decimal(9, 6) as diferenca,
    percent_rank() over (partition by cidade, produto, semana order by preco) as posicao
from semanal;

-- Só cidades com pelo menos 8 postos pesquisados na semana: com menos, a média é quase o próprio posto.
create view comparavel as
select * from preco where postos >= 8;
