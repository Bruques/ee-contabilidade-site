-- E&E Contabilidade — Indique e Ganhe: banco de dados (Supabase / PostgreSQL)
--
-- COMO USAR: no Supabase, abra "SQL Editor", cole este arquivo inteiro e clique em Run.
-- Pode rodar de novo sem medo: ele só cria o que ainda não existe.
--
-- COMO FUNCIONA A PROTEÇÃO
--  * Visitantes do site (papel "anon") NÃO leem nem alteram tabela nenhuma.
--    Só podem chamar a função enviar_indicacao(), que valida tudo e grava.
--  * Só a equipe logada (papel "authenticated") lê e edita as tabelas.
--    Por isso, em Authentication > Sign In / Providers, DESLIGUE o cadastro público
--    ("Allow new users to sign up") e crie o login da equipe à mão.
--  * Nenhuma chave secreta (service_role) vai para o site.

-- ------------------------------------------------------------------ tabelas

create table if not exists public.pessoas (
  id                 bigint generated always as identity primary key,
  nome               text not null check (char_length(nome) between 2 and 120),
  fone               text not null check (fone ~ '^[0-9]{10,11}$'),  -- só dígitos, com DDD. OBRIGATÓRIO: é o único jeito de contatar
  pix                text check (char_length(pix) <= 120),
  cliente            boolean not null default false,
  aceite_regras_em   timestamptz,                                    -- quando aceitou as regras (prova do consentimento)
  versao_regras      text check (char_length(versao_regras) <= 40),  -- qual versão das regras aceitou
  criado_em          timestamptz not null default now()
);
create index if not exists pessoas_fone_idx on public.pessoas (fone);

create table if not exists public.indicacoes (
  id                   bigint generated always as identity primary key,
  pessoa_id            bigint not null references public.pessoas (id) on delete cascade,
  nome                 text not null check (char_length(nome) between 2 and 120),
  fone                 text not null check (fone ~ '^[0-9]{10,11}$'),  -- só dígitos, com DDD. OBRIGATÓRIO
  servico              text not null default '' check (char_length(servico) <= 60),
  obs                  text not null default '' check (char_length(obs) <= 300),
  etapa                text not null default 'novo'
                       check (etapa in ('novo', 'reuniao', 'contato', 'fechou', 'pagar', 'pago', 'perdida')),
  d_indicada           date not null default ((now() at time zone 'America/Sao_Paulo')::date),
  d_fechou             date,
  d_recebido           date,
  d_pago               date,
  d_perdida            date,
  d_reuniao            date,
  d_reuniao_realizada  date,
  d_retorno            date,
  proximo              text not null default '' check (char_length(proximo) <= 300),
  etapa_anterior       text not null default '' check (etapa_anterior in ('', 'novo', 'reuniao', 'contato')),
  antes_da_reuniao     text not null default 'novo' check (antes_da_reuniao in ('novo', 'contato')),
  previsto             date,
  forma                text not null default '' check (char_length(forma) <= 60),
  combinado            numeric(12, 2) check (combinado > 0),
  valor                numeric(12, 2) check (valor > 0),
  origem               text not null default 'painel' check (origem in ('site', 'painel')),
  aceite_terceiro      boolean not null default false,   -- quem indicou declarou ter autorização do indicado
  repetida             boolean not null default false,   -- já havia indicação aberta com este telefone
  criado_em            timestamptz not null default now()
);
create index if not exists indicacoes_pessoa_idx on public.indicacoes (pessoa_id);
create index if not exists indicacoes_fone_idx on public.indicacoes (fone);
create index if not exists indicacoes_etapa_idx on public.indicacoes (etapa);

-- ------------------------------------------------ telefone obrigatório (decisão de 09/12/2026)
-- O telefone é o único meio de a equipe falar com a pessoa indicada e com quem indicou, então NUNCA
-- pode ficar vazio nem inválido (10 ou 11 dígitos, com DDD). Estas linhas fazem valer a regra também
-- em bancos criados antes dela. Seguro de rodar várias vezes.
alter table public.pessoas    drop constraint if exists pessoas_fone_check;
alter table public.pessoas    add  constraint pessoas_fone_check    check (fone ~ '^[0-9]{10,11}$');
alter table public.indicacoes drop constraint if exists indicacoes_fone_check;
alter table public.indicacoes add  constraint indicacoes_fone_check check (fone ~ '^[0-9]{10,11}$');

-- ------------------------------------------------------- acesso (RLS e grants)

alter table public.pessoas    enable row level security;
alter table public.indicacoes enable row level security;

revoke all on public.pessoas, public.indicacoes from anon, authenticated;
grant select, insert, update, delete on public.pessoas, public.indicacoes to authenticated;

drop policy if exists equipe_total on public.pessoas;
create policy equipe_total on public.pessoas
  for all to authenticated using (true) with check (true);

drop policy if exists equipe_total on public.indicacoes;
create policy equipe_total on public.indicacoes
  for all to authenticated using (true) with check (true);

-- ------------------------------------------------ envio público pelo site

create or replace function public.enviar_indicacao(
  p_nome            text,
  p_fone            text,
  p_pix             text,
  p_ind_nome        text,
  p_ind_fone        text,
  p_servico         text,
  p_obs             text,
  p_aceite_regras   boolean,
  p_aceite_terceiro boolean,
  p_versao          text,
  p_site            text default ''      -- isca anti-robô: pessoas deixam em branco
) returns void
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nome      text := btrim(coalesce(p_nome, ''));
  v_fone      text := regexp_replace(coalesce(p_fone, ''), '\D', '', 'g');
  v_pix       text := nullif(btrim(coalesce(p_pix, '')), '');
  v_ind_nome  text := btrim(coalesce(p_ind_nome, ''));
  v_ind_fone  text := regexp_replace(coalesce(p_ind_fone, ''), '\D', '', 'g');
  v_servico   text := btrim(coalesce(p_servico, ''));
  v_obs       text := btrim(coalesce(p_obs, ''));
  v_versao    text := left(btrim(coalesce(p_versao, '')), 40);
  v_servicos  text[] := array['Assessoria rural', 'Nota fiscal', 'Livro Caixa', 'Imposto de Renda',
                              'Gestão tributária', 'Holding rural', 'Certificado digital', 'Outro'];
  v_pessoa    bigint;
  v_repetida  boolean;
begin
  -- Robô preencheu a isca: finge que deu certo e não grava nada.
  if btrim(coalesce(p_site, '')) <> '' then
    return;
  end if;

  if p_aceite_regras is not true or p_aceite_terceiro is not true then
    raise exception 'aceite_obrigatorio';
  end if;

  -- Tira o código do país (55) se vier junto.
  if length(v_fone) in (12, 13) and left(v_fone, 2) = '55' then v_fone := substr(v_fone, 3); end if;
  if length(v_ind_fone) in (12, 13) and left(v_ind_fone, 2) = '55' then v_ind_fone := substr(v_ind_fone, 3); end if;

  if char_length(v_nome) not between 2 and 120 or char_length(v_ind_nome) not between 2 and 120 then
    raise exception 'nome_invalido';
  end if;
  if v_fone !~ '^[0-9]{10,11}$' or v_ind_fone !~ '^[0-9]{10,11}$' then
    raise exception 'telefone_invalido';
  end if;
  if v_fone = v_ind_fone then
    raise exception 'auto_indicacao';
  end if;
  if v_servico <> '' and not (v_servico = any (v_servicos)) then
    raise exception 'servico_invalido';
  end if;
  if char_length(v_obs) > 300 or char_length(coalesce(v_pix, '')) > 120 then
    raise exception 'texto_longo';
  end if;

  -- Freio contra enxurrada de envios (robôs e abuso).
  if (select count(*) from public.indicacoes
       where origem = 'site' and criado_em > now() - interval '1 hour') >= 40 then
    raise exception 'muitas_solicitacoes';
  end if;

  select id into v_pessoa from public.pessoas where fone = v_fone order by id limit 1;

  if v_pessoa is null then
    insert into public.pessoas (nome, fone, pix, aceite_regras_em, versao_regras)
    values (v_nome, v_fone, v_pix, now(), v_versao)
    returning id into v_pessoa;
  else
    -- Nunca troca nome nem Pix de quem já existe: evita desviar recompensa de outra pessoa.
    -- (A equipe confirma o Pix com a pessoa antes de pagar.)
    update public.pessoas
       set pix = coalesce(pix, v_pix), aceite_regras_em = now(), versao_regras = v_versao
     where id = v_pessoa;
  end if;

  if (select count(*) from public.indicacoes
       where pessoa_id = v_pessoa and origem = 'site' and criado_em > now() - interval '1 day') >= 10 then
    raise exception 'limite_diario';
  end if;

  v_repetida := exists (select 1 from public.indicacoes where fone = v_ind_fone and etapa <> 'perdida');

  insert into public.indicacoes (pessoa_id, nome, fone, servico, obs, origem, aceite_terceiro, repetida)
  values (v_pessoa, v_ind_nome, v_ind_fone, v_servico, v_obs, 'site', true, v_repetida);
end;
$$;

revoke all on function public.enviar_indicacao(text, text, text, text, text, text, text, boolean, boolean, text, text) from public;
grant execute on function public.enviar_indicacao(text, text, text, text, text, text, text, boolean, boolean, text, text) to anon, authenticated;

-- ---------------------------------------------------- retenção (LGPD)
-- Apaga indicações "Não fechou" com mais de N meses e quem ficou sem nenhuma indicação.
-- Só a equipe logada consegue chamar. Rode de tempos em tempos no SQL Editor:
--   select public.limpar_dados_antigos(12);

create or replace function public.limpar_dados_antigos(p_meses integer default 12)
returns jsonb
language plpgsql
security invoker
set search_path = public, pg_temp
as $$
declare
  v_ind integer;
  v_pes integer;
begin
  if p_meses < 1 then raise exception 'meses_invalido'; end if;

  delete from public.indicacoes
   where etapa = 'perdida'
     and coalesce(d_perdida, d_indicada) < ((now() at time zone 'America/Sao_Paulo')::date - (p_meses * 30));
  get diagnostics v_ind = row_count;

  delete from public.pessoas p
   where p.cliente = false
     and p.criado_em < now() - make_interval(days => p_meses * 30)
     and not exists (select 1 from public.indicacoes i where i.pessoa_id = p.id);
  get diagnostics v_pes = row_count;

  return jsonb_build_object('indicacoes_apagadas', v_ind, 'pessoas_apagadas', v_pes);
end;
$$;

revoke all on function public.limpar_dados_antigos(integer) from public, anon;
grant execute on function public.limpar_dados_antigos(integer) to authenticated;
