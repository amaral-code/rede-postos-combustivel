-- Médias por cidade e semana que a própria ANP publica em planilha, para conferir a leitura.
create table oficial as
select * from read_parquet('{raiz}/dados/oficial.parquet');
