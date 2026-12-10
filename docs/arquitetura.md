# Arquitetura do projeto E&E Contabilidade

Mapa para quem (pessoa ou IA) chega sem contexto. Atualizado em **09/12/2026**.
Para as regras de trabalho (o que editar, o que nunca fazer), leia primeiro o `AGENTS.md` na raiz.

## Visão geral

```
 Visitante ──► Site estático (HTML/CSS/JS) ──────────────► WhatsApp / telefone / e-mail / Instagram
                  │
                  └─ página "Indique e Ganhe" ──► função enviar_indicacao() ─┐
                                                                            ▼
 Equipe (login único) ──► Painel interno (/programa-indicacao/) ──► Supabase (PostgreSQL + login)
```

| Peça | O que é | Onde mora | Quem edita |
|---|---|---|---|
| Site institucional | HTML/CSS/JS puro, gerado por Python | este repositório | gerador em `ferramentas/` |
| Página Indique e Ganhe | formulário público + regras | `indique-e-ganhe.html` (gerada) | `ferramentas/indicacao.py` e `regras_indicacao.py` |
| Painel interno | CRM das indicações (HTML/JS à mão), com login | `programa-indicacao/` | à mão, veja `docs/painel.md` |
| Banco e login | Supabase (PostgreSQL), região São Paulo | nuvem; o SQL está em `supabase/schema.sql` | SQL, veja `docs/supabase.md` |
| Automações | sistema web separado (`sistema.` no domínio) | **outro repositório** (privado) | fora daqui |
| Domínio, DNS e hospedagem | Registro.br, Cloudflare | veja `docs/infra-dominio.md` | painéis das contas |

## Estado atual (09/12/2026)

- Site publicado no GitHub Pages (`main`), ainda **não** no domínio próprio.
- Página Indique e Ganhe, banco e testes: prontos na branch `feature/indique-ganhe-leads`
  (fora da `main`, aguardando revisão das donas e do jurídico).
- **Painel migrado para o Supabase** (login único da equipe), veja `docs/painel.md`. Formulário
  público e painel usam o mesmo banco: a indicação do site aparece no painel como "A contatar".
- Domínio ativo na Cloudflare nova; o site ainda não foi conectado ao Cloudflare Pages.

## Fluxo de dados do Indique e Ganhe

1. O visitante envia o formulário: `assets/js/indicacao.js` chama `enviar_indicacao()` no Supabase.
2. A função valida, cria ou reaproveita a pessoa (pelo telefone) e grava a indicação na etapa `novo`.
3. A equipe entra no painel com o login único e trabalha as etapas (`novo` → `reuniao` →
   `contato` → `fechou` → `pagar` → `pago`, ou `perdida`).
4. Só a equipe logada lê e altera as tabelas. O visitante só consegue **enviar**.

## Arquivos de configuração que você vai querer achar

| O que | Arquivo |
|---|---|
| Contatos do escritório (WhatsApp, e-mail, Instagram) e endereço do formulário geral | `CONFIG` no topo de `assets/js/site.js` |
| URL e chave **pública** do Supabase | `assets/js/supabase-config.js` |
| Texto das regras e versão (`VERSAO`) | `ferramentas/regras_indicacao.py` |
| Política de privacidade e termos | `LEGAL_PRIV` e `LEGAL_TERMOS` em `ferramentas/gerar_paginas.py` |
| Lista de serviços do formulário | `SERVICOS` em `regras_indicacao.py` (e a mesma lista em `supabase/schema.sql` e `programa-indicacao/painel.js`) |

## Testes que existem

| Teste | Como rodar | O que cobre |
|---|---|---|
| Script do formulário | `node ferramentas/testes/form_indicacao.test.js` | travar o botão, corpo enviado, mensagens |
| Camada de dados do painel | `node ferramentas/testes/dados_painel.test.js` | login, tradução, ids temporários, gravar só o que mudou |
| Painel de ponta a ponta | `node ferramentas/testes/painel_e2e.js` | Chrome real contra um Supabase falso |
| Segurança do banco | `bash supabase/testar.sh` (`--gravar` grava 1 linha de teste) | visitante não lê nem altera; validações da função |
| SEO técnico | `python3 ferramentas/testes/seo.test.py` | canônicas, sitemap, noindex, JSON-LD, links; veja `seo.md` |
| Visual | veja "Rodar e conferir" no `AGENTS.md` | conferir no navegador, computador e celular |

## Armadilhas já encontradas

- Prints com Chrome headless mostram texto invisível por causa das animações de rolagem.
  Use `--force-prefers-reduced-motion` ao tirar print.
- O `sed -i` do macOS exige `sed -i ''`; para editar arquivos, prefira as ferramentas de edição.
- A mesma lista de serviços existe em 3 lugares (regras, SQL, painel). Mude os três juntos.
