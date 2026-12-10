# Domínio, DNS e hospedagem

Atualizado em **09/12/2026**. Esta página não guarda senhas, e-mails de conta nem chaves.
Os acessos ficam num gerenciador de senhas e na documentação privada da pessoa responsável.

## Mapa

| Peça | Serviço | Situação |
|---|---|---|
| Registro do domínio `eecontabil.com.br` | Registro.br | pago até 01/09/2029 |
| DNS do domínio | **Cloudflare** (conta nova do escritório) | ativo desde 09/12/2026; servidores `autumn` e `trevor` |
| Site | planejado: **Cloudflare Pages**, a partir do GitHub | ainda não conectado; hoje está no GitHub Pages |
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

## Como publicar o site no domínio (a fazer)

1. Cloudflare → **Workers & Pages** → criar projeto **Pages** conectado ao repositório do GitHub
   (que está na conta pessoal do desenvolvedor, por decisão provisória).
2. Build: sem comando de build; diretório de saída: a raiz do repositório.
3. Em **Custom domains**, adicionar `eecontabil.com.br` e `www.eecontabil.com.br`. A Cloudflare ajusta o
   DNS; remova antes os `A`/`AAAA` antigos de `@` (eles apontam para uma página estacionada).
4. Conferir `https://eecontabil.com.br`, `https://www...` e, **de novo**, `https://app.eecontabil.com.br`.
5. Só publicar a página Indique e Ganhe depois da revisão das donas e do jurídico.
6. Seguir as verificações de `seo.md` (redirecionamento do `www`, 404, bloqueio de robôs, Search Console).

## Contas e quem é dono de quê

Princípio: **as contas são do escritório**, com o desenvolvedor como convidado (papel Administrator).
Assim ninguém perde o acesso se a relação mudar.

| Serviço | Dono | Observação |
|---|---|---|
| Registro.br | escritório (CNPJ) | contato do domínio é a dona |
| Cloudflare | escritório | desenvolvedor convidado ou usando o login da dona |
| Supabase | desenvolvedor, por enquanto | **convidar a dona como Owner da organização** |
| GitHub (repositório do site) | desenvolvedor | decisão provisória |
