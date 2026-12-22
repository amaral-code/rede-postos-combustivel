-- Pouso: texto da ANP vira tipo. Um valor que não converte para a carga; não vira nulo em silêncio.
-- A semana vai de domingo a sábado, como na planilha oficial de médias.
-- Linhas totalmente vazias (um arquivo termina com milhares delas) são contadas em q06 e saem aqui.
create table cru as
select * from read_parquet('{pasta}/preco_*.parquet', filename = true);

create table coleta as
select
    uf,
    municipio,
    regexp_replace(cnpj, '[^0-9]', '', 'g') as cnpj,
    produto,
    strptime(coleta, '%d/%m/%Y')::date as dia,
    (date_trunc('week', strptime(coleta, '%d/%m/%Y') + interval 1 day) - interval 1 day)::date as semana,
    replace(preco, ',', '.')::decimal(9, 3) as preco,
    unidade,
    bandeira,
    -- os três primeiros números do CEP separam regiões dentro de uma cidade grande
    left(regexp_replace(cep, '[^0-9]', '', 'g'), 3) as regiao
from cru
where produto <> '';
