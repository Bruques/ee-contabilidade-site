# SEO e buscas com IA

Atualizado em **09/12/2026**. Implementado na branch `feature/seo` (ainda não publicado).

## Como funciona (tudo sai do gerador)

| Peça | Onde |
|---|---|
| Domínio canônico (`https://eecontabil.com.br`, sem `www`), canônicas, Open Graph, contatos no HTML | `ferramentas/layout.py` (`DOMINIO`, `url()`, `documento()`) |
| Dados estruturados da home | `ferramentas/home.py` (`dados_estruturados()`) |
| `Article` e `BreadcrumbList` | `ferramentas/paginas.py` |
| `sitemap.xml`, `robots.txt`, `_headers`, `404.html` | `ferramentas/gerar_paginas.py` (**não editar à mão**) |
| Resumo e fontes oficiais de cada guia | campos `resumo` e `fontes` em `ARTIGOS` |

Contatos continuam vindo de `CONFIG` em `assets/js/site.js`; o gerador os lê dali. **Mudou um contato:
rode o gerador de novo.**

Conferir: `python3 ferramentas/testes/seo.test.py` (esperado `TUDO OK`).

## O que entra na busca

- **Entra (e está no sitemap):** home, hub de conteúdos e os 6 guias.
- **Fora (`noindex`):** `privacidade.html` e `termos.html` (texto provisório, `indexar=False` em
  `paginas.legal`), `404.html`, painel interno, e `indique-e-ganhe.html` **enquanto `VERSAO` tiver
  "rascunho"** (volta sozinha quando as regras forem aprovadas).

URLs canônicas não têm `.html` nem `index.html` (o Cloudflare redireciona `.html` para a forma
sem extensão). Os links internos para páginas ainda usam `.html`, para funcionar também em servidor local.

## Publicação: fazer junto com o domínio

As canônicas apontam para `eecontabil.com.br`. **Publique esta mudança na mesma ocasião em que o domínio
for conectado** à Cloudflare (passos em `infra-dominio.md`); antes disso elas apontariam para um
endereço que ainda não mostra o site.

## Verificações depois de publicar

1. `https://eecontabil.com.br/` responde 200; `/index.html` e `/conteudos/x.html` redirecionam para a
   forma sem extensão; um endereço inexistente responde **404** (não a home).
2. Criar na Cloudflare uma **Redirect Rule** 301 de `www.eecontabil.com.br/*` para
   `https://eecontabil.com.br/*`, preservando caminho e parâmetros. `_redirects` não faz isso. **A regra
   não pode atingir `app.`** (nem usar curinga de subdomínio).
3. `http://` redireciona para `https://` ("Always Use HTTPS"). Essa opção vale para a zona toda: como o
   `app.` está em DNS only, não passa por ela, mas confira que ele continua abrindo.
4. Cloudflare → Security/AI Crawl Control: conferir que **não** há bloqueio de "AI bots" nem
   `robots.txt` gerenciado barrando o `OAI-SearchBot`. Domínios novos podem vir com isso ligado.
   Depois: `curl -I -A "OAI-SearchBot" https://eecontabil.com.br/` deve dar 200 (teste só aproximado,
   o robô real é identificado também pelo IP).
5. `/robots.txt` e `/sitemap.xml` abrem; o endereço `*.workers.dev` devolve `X-Robots-Tag: noindex`.
6. GitHub Pages: o endereço `bruques.github.io/ee-contabilidade-site/` continuará mostrando uma cópia, com
   canônica para o domínio (o `robots.txt` dali é ignorado, por estar numa subpasta). Depois do domínio
   no ar, **desligar o GitHub Pages** (Settings → Pages) para eliminar a duplicata.

## Google

1. [Search Console](https://search.google.com/search-console): adicionar propriedade do tipo **Domínio**
   `eecontabil.com.br`, com o registro TXT na Cloudflare (adicionar o TXT, sem mexer nos outros). Usar
   conta Google do escritório.
2. Sitemaps → enviar `https://eecontabil.com.br/sitemap.xml`.
3. Inspeção de URL → home → "Testar URL ativa" → "Solicitar indexação". Repetir nos guias principais.
4. Testar a home e um guia no [Teste de resultados avançados](https://search.google.com/test/rich-results).
5. [Perfil da Empresa](https://business.google.com): reivindicar ou criar **um perfil por unidade**, com
   o mesmo nome e telefone do site, e informar `https://eecontabil.com.br` no campo Website. Depois, trocar
   o link "Ver no mapa" (hoje é uma busca) pelo link do perfil.
6. Acompanhar mensalmente impressões, cliques e consultas no Search Console. No ChatGPT, observar visitas
   com `utm_source=chatgpt.com` (só se houver ferramenta de estatísticas; hoje não há). Aparecer em buscas
   ou ser citado por IA **não é garantido**.

## A confirmar com as sócias

- Endereço completo (rua, número, CEP) de Bom Repouso e de Bueno Brandão.
- Horário de atendimento de cada unidade.
- Telefone próprio de cada unidade, ou se `(35) 99938-1046` vale para as duas.
- Nome exato usado no Google Maps, razão social, CNPJ e registro no CRC.
- Se o e-mail público deve ser mesmo o pessoal `eliete@…`.

Com isso, completar `location` em `dados_estruturados()` com `streetAddress`, `postalCode` e
`openingHoursSpecification`, e mostrar o mesmo na página.

## Revisão técnica dos guias (antes de enviar o sitemap)

Os guias mostram o aviso "[TODO: revisão técnica…]". Resolver antes de pedir indexação.

- Reforma e CBS/IBS: a LC 214/2025 já teve alterações posteriores (ex.: LC 227/2026); conferir o texto
  consolidado, o limite de receita do produtor e o cronograma.
- Nota fiscal: confirmar a regra atual de nota eletrônica do produtor em MG e citar a fonte oficial.
- Imposto de Renda: critérios de obrigatoriedade do ano e percentual da forma simplificada.
- Holding e planejamento: sem fonte citada; revisar.

Dúvidas que os guias ainda não respondem (só escrever com revisão): quem é obrigado a emitir NFP-e e a
partir de quando; quem precisa declarar IR pela atividade rural; quem será contribuinte de IBS/CBS; quem
precisa de LCDPR.

## Referências

- [Google: recursos de IA e o seu site](https://developers.google.com/search/docs/appearance/ai-features):
  sem requisitos especiais além do SEO comum.
- [OpenAI: rastreadores](https://developers.openai.com/api/docs/bots): `OAI-SearchBot` (busca) e `GPTBot`
  (treinamento) são controlados separadamente.
- [Cloudflare Workers: como o HTML é servido](https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/)
