# Guia para agentes — site E&E Contabilidade

Leia antes de mexer. Textos em português do Brasil.

## O que é
Site institucional estático de um escritório de contabilidade rural (Bom Repouso e Bueno
Brandão, MG). HTML, CSS e JavaScript puro; um gerador em Python (só biblioteca padrão).
Sem npm, framework ou backend. Publicado pelo GitHub Pages a partir da `main`:
https://bruques.github.io/ee-contabilidade-site/

**Este repositório é público e o que está na `main` vai para o ar.** Não coloque aqui dados de
clientes, senhas, chaves ou informações internas.

## Regra mais importante: páginas geradas
`index.html`, `privacidade.html`, `termos.html` e tudo em `conteudos/` são **gerados**.
Não edite esses HTML à mão: a próxima geração apaga a mudança. Edite o gerador e rode, na raiz:

    python3 ferramentas/gerar_paginas.py

Faça commit do gerador **e** do HTML gerado.

| Quero mudar | Onde |
|---|---|
| Artigos, assuntos do atendimento, textos legais | `ferramentas/gerar_paginas.py` |
| Página inicial | `ferramentas/home.py` |
| Hub de conteúdos, artigo e página legal | `ferramentas/paginas.py` |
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

## Programa de indicação (`programa-indicacao/`)
Painel "Indique e Ganhe", escrito à mão (fora do gerador), com `noindex` e sem link no site.
A versão atual está na `main` desde 09/12/2026. Por ora não há banco: está planejado migrar
para o Supabase (veja a decisão de hospedagem com a pessoa responsável).
- Dados só no `localStorage` do navegador (chave `ee-indique-ganhe-v2`): cada computador vê os seus.
  Não há login. Não mude o formato sem migrar (veja `normaliza` e `migra` em `painel.js`).
- Recompensa: valor integral do 1º honorário pago pelo indicado.
- Ao alterar `painel.js` ou `painel.css`, aumente o `?v=` no `index.html` da pasta.

## Rodar e conferir
    python3 -m http.server 8000 --bind 127.0.0.1

Não há testes automáticos. Confira no navegador, em largura de computador e de celular.

## Cuidados
- Confira a branch atual antes de editar.
- Não faça commit, push ou merge sem a pessoa pedir: um push na `main` publica o site.
- As ferramentas internas (automações) ficam em outro projeto, não aqui.
