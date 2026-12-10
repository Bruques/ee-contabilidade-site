# Guia para agentes — site E&E Contabilidade

Leia antes de mexer. Textos em português do Brasil.

## O que é
Site institucional estático de um escritório de contabilidade rural (Bom Repouso e Bueno
Brandão, MG). HTML, CSS e JavaScript puro; um gerador em Python (só biblioteca padrão).
Sem npm nem framework. O único "backend" é o Supabase (banco e login), usado pelo programa de
indicação. Publicado pelo GitHub Pages a partir da `main`: https://bruques.github.io/ee-contabilidade-site/
(o domínio próprio `eecontabil.com.br` já está na Cloudflare, mas o site ainda não foi conectado a ele).

**Documentação detalhada em `docs/`:** `arquitetura.md` (mapa geral e estado atual), `supabase.md`
(banco, segurança, testes), `infra-dominio.md` (domínio, DNS, hospedagem, o que NÃO quebrar) e
`seo.md` (busca, canônicas, passos pós-publicação), `painel.md` (painel da equipe) e `revisao-programa-indicacao.md` (decisões pendentes das donas).

**Este repositório é público e o que está na `main` vai para o ar.** Não coloque aqui dados de
clientes, senhas, chaves ou informações internas.

## Regra mais importante: páginas geradas
`index.html`, `privacidade.html`, `termos.html`, `indique-e-ganhe.html` `404.html`, `sitemap.xml`, `robots.txt`, `_headers` e tudo em `conteudos/` são **gerados**.
Não edite esses HTML à mão: a próxima geração apaga a mudança. Edite o gerador e rode, na raiz:

    python3 ferramentas/gerar_paginas.py

Faça commit do gerador **e** do HTML gerado.

| Quero mudar | Onde |
|---|---|
| Artigos, assuntos do atendimento, textos legais | `ferramentas/gerar_paginas.py` |
| Página inicial | `ferramentas/home.py` |
| Hub de conteúdos, artigo e página legal | `ferramentas/paginas.py` |
| Página pública Indique e Ganhe (formulário e estrutura) | `ferramentas/indicacao.py` |
| **Texto das regras** do programa e versão (`VERSAO`) | `ferramentas/regras_indicacao.py` |
| Formulário Indique e Ganhe (envio, travas, mensagens) | `assets/js/indicacao.js` (manual) |
| URL e chave **públicas** do Supabase | `assets/js/supabase-config.js` (manual) |
| Banco: tabelas, regras de acesso, função de envio | `supabase/schema.sql` (rodar no SQL Editor) |
| Cabeçalho, rodapé, menu, ícones, `<head>` | `ferramentas/layout.py` |
| Visual | `assets/css/style.css` (manual) |
| Menu mobile, galeria, atendimento, formulário, contatos | `assets/js/site.js` (manual) |
| Animações | `assets/js/motion.js` (manual; usa `assets/vendor/gsap.min.js`) |
| Imagens usadas no site | `imagens/web/` (prompts em `ferramentas/prompts-imagens.md`) |

## Convenções
- Contatos e formulário ficam em `CONFIG`, no topo de `assets/js/site.js`. Campos vazios mantêm o
  canal escondido. `whatsappDemo` é um número fictício, do modo demonstração.
- **Não invente dados** (telefone, CNPJ, endereço, depoimentos, números). O que falta fica marcado
  com `TODO`; os textos legais ainda precisam de revisão jurídica.
- Artigos são informativos e tratam de legislação: não afirme regra tributária sem fonte.
- O site precisa funcionar sem JavaScript e respeitar "reduzir movimento".
- Cores e fontes: variáveis em `:root` no `style.css`.

## Programa de indicação
Há duas partes que se completam. **Leia `docs/supabase.md` antes de mexer em qualquer uma.**

**1. Página pública** (`indique-e-ganhe.html`, gerada): formulário + regras, indexável, com link no
rodapé. Quem indica informa os próprios dados e os da pessoa indicada; o envio chama a função
`enviar_indicacao()` do Supabase. O botão de enviar só liga com as duas caixas de confirmação
marcadas. Sem `supabase-config.js` preenchido, a página mostra "cadastro indisponível".
O texto das regras vive em `ferramentas/regras_indicacao.py` (itens `TODO` = decisões das donas).
Ao mudar o **sentido** de uma regra, aumente `VERSAO`: o banco guarda qual versão cada pessoa aceitou.

**2. Painel interno** (`programa-indicacao/`, escrito à mão, fora do gerador): `noindex` e sem link no
site. Dados no **Supabase**, com **login único da equipe** (tela de entrada no próprio painel). A
indicação enviada pelo site aparece nele como "A contatar", com o selo "Pelo site". **Leia
`docs/painel.md` antes de mexer**: ele explica como o painel grava (ids temporários, gravação só do que
mudou, `return fim(...)` nos formulários) e o que cada arquivo faz.
- A camada de banco é `programa-indicacao/dados.js`; as telas são `painel.js`.
- Recompensa: valor integral do 1º honorário pago pelo indicado.
- Ao alterar `painel.js`, `dados.js` ou `painel.css`, aumente o `?v=` no `index.html` da pasta.
- Os dados antigos (versão que guardava no navegador, chave `ee-indique-ganhe-v2`) só são lidos para
  oferecer "importar"; não mude `normaliza`/`migra` sem cuidado.

**Regras de segurança (inegociáveis):** o visitante nunca lê nem altera tabelas, só chama
`enviar_indicacao()`; nenhuma chave `service_role`/secret no repositório; cadastro público de usuários
do Supabase desligado; nome e Pix de quem já existe nunca são sobrescritos por envio público.

## Testes
| O quê | Comando |
|---|---|
| Script do formulário (sem rede) | `node ferramentas/testes/form_indicacao.test.js` |
| Segurança e validações do banco (rede) | `bash supabase/testar.sh` (`--gravar` grava 1 linha de teste; apague depois) |
| Camada de dados do painel (sem rede) | `node ferramentas/testes/dados_painel.test.js` |
| SEO do HTML gerado (sem rede) | `python3 ferramentas/testes/seo.test.py` |
| Painel inteiro num Chrome, banco falso | `node ferramentas/testes/painel_e2e.js` (precisa de Node 22+ e Chrome) |

Rode os testes ao mexer em `indicacao.js`, `indicacao.py`, `dados.js`, `painel.js` ou `schema.sql`.
Esperado: `OK` / `TUDO OK`. Os testes não cobrem o login real: confira o painel à mão depois de mudanças.

## Rodar e conferir
    python3 -m http.server 8000 --bind 127.0.0.1

Além dos testes acima, confira no navegador, em largura de computador e de celular. Para tirar print
com Chrome headless use `--force-prefers-reduced-motion`, senão as animações escondem o texto.

## Cuidados
- Confira a branch atual antes de editar.
- Não faça commit, push ou merge sem a pessoa pedir: um push na `main` publica o site.
- As ferramentas internas (automações) ficam em outro projeto, não aqui.
- **Não mexa no registro DNS `app.eecontabil.com.br`**: é um sistema em uso das donas (veja
  `docs/infra-dominio.md`).
- Textos legais e regras do programa são rascunho: não afirme regra legal (LGPD, CRC/CFC, tributária)
  sem fonte; deixe como `TODO` para revisão jurídica.
