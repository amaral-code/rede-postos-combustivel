-- Uma view por checagem, com as linhas que falham. De q01 a q05, qualquer linha para a carga.

-- Preço por outra unidade não pode ser comparado com preço por litro.
create view q01_unidade as
select * from coleta where unidade <> 'R$ / litro';

-- Vírgula perdida vira preço dez vezes maior. Os limites são folgados: o maior preço real é de R$ 9,99.
create view q02_preco_impossivel as
select * from coleta where preco is null or preco not between 2 and 15;

create view q03_cnpj_invalido as
select * from coleta where length(cnpj) <> 14;

-- Semana sem nenhuma coleta no meio da série quer dizer arquivo faltando.
-- A de 18/09/2022 falta na fonte: a planilha nacional da ANP cita 5.016 postos de diesel S10 nela, e o
-- arquivo aberto não traz nenhum. Fica como exceção conhecida, porque a análise começa em 2023.
create view q04_semana_faltando as
select s.semana
from (select unnest(generate_series(min(semana), max(semana), interval 7 day))::date as semana from coleta) s
anti join coleta using (semana)
where s.semana <> date '2022-09-18';

-- Os meses recentes vêm em dois arquivos, um por grupo de combustível. Se um deles faltar, some um produto.
create view q05_produto_faltando as
select mes, count(distinct produto) as produtos
from (select date_trunc('month', dia) as mes, produto from coleta)
group by mes
having count(distinct produto) <> 3;

-- Daqui para baixo são avisos: a carga continua e o número aparece nas respostas.
create view q06_linha_vazia as
select * from cru where produto = '';

create view q07_posto_repetido_na_semana as
select cnpj, municipio, produto, semana from coleta group by all having count(*) > 1;

create view q08_longe_da_media_da_cidade as
select * from preco where postos >= 8 and abs(preco / media_cidade - 1) > 0.25;

create view q09_cnpj_em_duas_cidades as
select cnpj from coleta group by cnpj having count(distinct uf || municipio) > 1;

-- A empresa que fazia a pesquisa mudou em 2022: a cobertura caiu e voltou aos poucos.
create view q10_semana_com_pouca_coleta as
select semana, count(*) as precos
from coleta
group by semana
having count(*) < 0.6 * (select median(n) from (select count(*) as n from coleta group by semana));
