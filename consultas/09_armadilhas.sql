-- Pergunta: que defeitos da fonte mudariam o resultado de quem não os visse?
-- Por que importa: nenhum deles dá erro na leitura.
-- Técnica: uma contagem por defeito, reunidas com union all.
select 'linhas vazias no fim de um arquivo' as defeito, count(*)::bigint as casos from q06_linha_vazia
union all select 'posto com dois preços na mesma semana', count(*) from q07_posto_repetido_na_semana
union all select 'preço a mais de 25% da média da cidade', count(*) from q08_longe_da_media_da_cidade
union all select 'posto com o CNPJ escrito de dois jeitos, com e sem pontuação', count(*)
from (select 1 from cru where produto <> '' group by regexp_replace(cnpj, '[^0-9]', '', 'g') having count(distinct contains(cnpj, '/')) > 1)
union all select 'CNPJ em duas cidades', count(*) from q09_cnpj_em_duas_cidades
union all select 'semanas com pouca coleta', count(*) from q10_semana_com_pouca_coleta
union all select 'postos que mudaram de VIBRA para VIBRA ENERGIA: mesma marca, outro nome', count(*)
from (select cnpj from coleta group by cnpj having bool_or(bandeira = 'VIBRA') and bool_or(bandeira = 'VIBRA ENERGIA'));
