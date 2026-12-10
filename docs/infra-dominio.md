# Domínio, DNS e hospedagem

Atualizado em **09/12/2026**. Esta página não guarda senhas, e-mails de conta nem chaves.
Os acessos ficam num gerenciador de senhas e na documentação privada da pessoa responsável.

## Mapa

| Peça | Serviço | Situação |
|---|---|---|
| Registro do domínio `eecontabil.com.br` | Registro.br | pago até 01/09/2029 |
| DNS do domínio | **Cloudflare** (conta nova do escritório) | ativo desde 09/12/2026; servidores `autumn` e `trevor` |
| Site | **Cloudflare Workers** (arquivos estáticos), a partir do GitHub | ainda não conectado; hoje está no GitHub Pages |
| Automações | planejado: Cloudflare Pages em `sistema.eecontabil.com.br` | repositório privado separado |
| Banco e login | Supabase | pronto, veja `docs/supabase.md` |
| E-mail profissional | **outro domínio** (`eecontabilidade.com.br`), fora do escritório | não mexer; veja abaixo |

## NÃO QUEBRAR: `app.eecontabil.com.br`

Existe um registro `CNAME` `app` apontando para a Amazon (CloudFront). É um sistema **em uso** das
donas (Agronota), feito por outra pessoa. Está em **DNS only** (nuvem cinza) na Cloudflare, igual ao
que era antes da migração.

- Não apague, não edite e **não ative o proxy (nuvem laranja)** nesse registro.
- Ao publicar o site, troque apenas os registros `A`/`AAAA` do domínio principal (`@`). Não toque no `app`.

## E-mail

O endereço de e-mail do escritório usa `eecontabilidade.com.br` (com "dade"), um domínio
**diferente** do site, registrado no nome de uma pessoa física, não do CNPJ do escritório.
`eecontabil.com.br` **não tem registro MX**: hoje não recebe e-mail. Risco a conversar com as donas:
se aquele outro domínio não for renovado, o e-mail some. Solução futura: e-mail em `@eecontabil.com.br`.

## Histórico da migração de DNS (09/12/2026)

1. Domínio estava no DNS de uma conta Cloudflare antiga, sem acesso.
2. Criada conta nova no e-mail da dona; domínio adicionado; o registro `app` foi conferido para ficar
   idêntico (e consultado direto nos servidores novos antes da troca).
3. No Registro.br, servidores DNS trocados de `blair`/`chris` para `autumn`/`trevor`.
4. **Reversão, se algo quebrar:** no Registro.br, recolocar `blair.ns.cloudflare.com` e
   `chris.ns.cloudflare.com`. A conta antiga não foi tocada.

## Como publicar o site no domínio (em andamento)

Usa **Cloudflare Workers com arquivos estáticos** (o fluxo que o painel oferece hoje), não o Pages.
Configuração em `wrangler.jsonc`; o que **não** vai ao ar está em `.assetsignore` (ao criar pasta ou
arquivo interno na raiz, inclua lá).

1. Cloudflare → **Compute → Workers & Pages → Create application → From Git repository**.
2. Nome do projeto `ee-contabilidade-site` (igual ao `name` do `wrangler.jsonc`); sem build command;
   deploy command `npx wrangler deploy`; branch `main`.
3. Testar o endereço `*.workers.dev` (ele responde `noindex`).
4. DNS: apagar só os registros `A`/`AAAA` antigos de `@`. **Nunca o `app`.**
5. No projeto: **Settings → Domains & Routes → Add → Custom domain**: `eecontabil.com.br` e `www`.
6. Conferir o site e, **de novo**, `https://app.eecontabil.com.br`. Depois, seguir `seo.md`.

O repositório está na conta pessoal do desenvolvedor (decisão de 09/12/2026).

## Contas e quem é dono de quê

Princípio: **as contas são do escritório**, com o desenvolvedor como convidado (papel Administrator).
Assim ninguém perde o acesso se a relação mudar.

| Serviço | Dono | Observação |
|---|---|---|
| Registro.br | escritório (CNPJ) | contato do domínio é a dona |
| Cloudflare | escritório | desenvolvedor convidado ou usando o login da dona |
| Supabase | desenvolvedor, por enquanto | **convidar a dona como Owner da organização** |
| GitHub (repositório do site) | desenvolvedor | decisão provisória |
