# Supabase: banco e login do Indique e Ganhe

Projeto Supabase da E&E, região **São Paulo**. A URL e a chave **pública** estão em
`assets/js/supabase-config.js`. Esta página explica o modelo, as regras de segurança e como mexer.

> **Regra de ouro:** este repositório é público. Aqui só entra a chave pública (`sb_publishable_...`
> ou `anon`). **Nunca** coloque a `service_role` / `sb_secret_...`, a senha do banco ou a senha do login
> da equipe em nenhum arquivo, commit ou mensagem.

## Tabelas (definidas em `supabase/schema.sql`)

**`pessoas`**: quem indica (e, no painel, também clientes). Colunas principais: `nome`, `fone` (só
dígitos), `pix` (opcional), `cliente`, `aceite_regras_em` e `versao_regras` (prova do consentimento).

**`indicacoes`**: cada pessoa indicada. Liga-se à pessoa por `pessoa_id` (`on delete cascade`: apagar
a pessoa apaga as indicações dela). Campos de etapa e datas espelham o painel (`etapa`, `d_indicada`,
`d_fechou`, `d_recebido`, `d_pago`, `valor`, `combinado` etc.). Campos de proteção:
`origem` (`site` ou `painel`), `aceite_terceiro` (o indicador declarou ter autorização do indicado),
`repetida` (já havia indicação aberta com esse telefone).

Etapas: `novo` (A contatar), `reuniao`, `contato` (Em negociação), `fechou` (Aguardando 1º honorário),
`pagar` (Recompensa a pagar), `pago`, `perdida` (Não fechou). Mesmas chaves do `painel.js`.

## Como a segurança funciona (não quebre isto)

1. As duas tabelas têm **RLS ligado** e **nenhum privilégio para `anon`**. O visitante não lê, não
   insere, não altera, não apaga.
2. O visitante só tem `EXECUTE` em `enviar_indicacao(...)`. Ela é `security definer`: valida tudo e
   grava com os privilégios do dono. Por isso o formulário público é seguro.
3. A equipe logada (`authenticated`) tem leitura e escrita total, por política `equipe_total`.
   Isso só é seguro **porque o cadastro público está desligado** (`disable_signup: true`) e os
   usuários são criados à mão no painel do Supabase. Se alguém religar o cadastro, qualquer pessoa
   viraria "equipe". Confira com: `curl -s "$URL/auth/v1/settings" -H "apikey: $CHAVE"` e veja
   `disable_signup`.
4. `enviar_indicacao` **nunca** altera nome ou Pix de uma pessoa que já existe (só preenche o Pix se
   estiver vazio). Isso impede desviar a recompensa de outra pessoa. Não "melhore" isso para um upsert.
5. Proteções contra abuso na função: campo-isca `p_site`, limite de 40 envios por hora no total e 10 por
   dia por pessoa, bloqueio de indicar a si mesmo, validação de telefone, nome, serviço e tamanhos.

## Como aplicar ou mudar o schema

1. Edite `supabase/schema.sql`. Ele é **idempotente** (`create ... if not exists`, `create or replace`):
   pode ser rodado de novo sem apagar dados.
2. Supabase → **SQL Editor** → nova consulta → colar → **Run**.
3. Mudança que **remove ou renomeia coluna** não é coberta pelo arquivo: escreva uma migração à parte
   (`alter table ...`) e preserve os dados. Avise a pessoa responsável antes.
4. Se mudar a assinatura de `enviar_indicacao`, atualize também `assets/js/indicacao.js` (corpo do
   `fetch`), `supabase/testar.sh` e rode os dois testes.
5. Se mudar a lista de serviços, mude nos três lugares (veja `docs/arquitetura.md`).

## Login da equipe

- É um login único e compartilhado (e-mail e senha), criado em **Authentication → Users**.
- Para trocar a senha ou criar outro usuário: mesma tela. Marque "Auto Confirm User" ao criar.
- O painel (`programa-indicacao/dados.js`) entra por `POST /auth/v1/token?grant_type=password` com a
  chave pública, guarda o token no navegador e o renova sozinho. Depois de logado, as chamadas usam o
  token do usuário e passam pela política `equipe_total`. Detalhes em `docs/painel.md`.

## Mudanças no schema já aplicadas

- **09/12/2026, telefone obrigatório:** decisão do projeto: o telefone é o único meio de a equipe falar com
  quem indicou e com quem foi indicado, então **nunca** pode ficar vazio. `pessoas.fone` e `indicacoes.fone`
  têm `check (fone ~ '^[0-9]{10,11}$')` (só dígitos, DDD + número, sem o 55). O arquivo recria a restrição
  de forma idempotente: quem já rodou o schema antes **precisa rodar o arquivo de novo** (é seguro; se
  houver linha antiga com telefone fora do padrão, o SQL acusa erro e ela precisa ser corrigida antes).
  Não volte a aceitar `''` sem decisão explícita das donas.

## Testar

```bash
bash supabase/testar.sh            # seguro: não grava nada
bash supabase/testar.sh --gravar   # grava 1 envio válido: apague "TESTE APAGAR" no Table Editor depois
```

Resultado esperado: `TUDO OK`. Qualquer `FALHA` em "Visitante NÃO pode ler..." é um **problema de
segurança**: pare e corrija antes de publicar.

## Retenção e pedidos de titulares (LGPD)

- `select public.limpar_dados_antigos(12);` (SQL Editor, logado como dono) apaga indicações
  "Não fechou" com mais de 12 meses e pessoas sem nenhuma indicação. O prazo definitivo ainda
  precisa ser decidido pelas donas (veja `docs/revisao-programa-indicacao.md`).
- Para atender "apague meus dados": apague a linha em `pessoas` (as indicações dela caem junto) e,
  se for a pessoa indicada, apague a linha em `indicacoes`. O painel ainda não tem botão para isso.

## Limites do plano gratuito (conferir em supabase.com/pricing)

Projeto gratuito pode **pausar após cerca de uma semana sem uso** e não tem backup automático.
O painel deve manter o botão "Baixar cópia". Se o escritório passar a depender disso no dia a dia,
considere o plano pago.
