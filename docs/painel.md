# Painel interno do Indique e Ganhe (`programa-indicacao/`)

Painel da equipe (dona e funcionárias) para trabalhar as indicações. Escrito à mão, fora do gerador,
`noindex`, sem link no site. Atualizado em **09/12/2026**.

## Como a equipe acessa

- **Endereço:** `/programa-indicacao/` no site (hoje `https://bruques.github.io/ee-contabilidade-site/programa-indicacao/`;
  depois de ligar o domínio, `https://eecontabil.com.br/programa-indicacao/`).
- **Login único e compartilhado** (e-mail e senha), criado em Supabase → Authentication → Users.
  Não há cadastro: ninguém consegue criar conta sozinho.
- Não há link para o painel no site; a equipe deve guardar o endereço nos favoritos.
- A sessão fica guardada no navegador (`localStorage`, chave `ee-indique-sessao`) e é renovada sozinha.
  O botão **Sair** (aba Ajustes) apaga a sessão. Em computador compartilhado, saia ao terminar.

## Como o cliente chega ao programa

Pelo formulário público `/indique-e-ganhe.html` (link no rodapé do site). Ele grava no banco e a
indicação aparece sozinha no painel como **"A contatar"**, com o selo **"Pelo site"**.

## Arquivos

| Arquivo | Papel |
|---|---|
| `index.html` | casca da página: topo, tela de login (`#entrar`), área do painel (`#view`), janela (`#modal`) |
| `painel.js` | **telas e ações** (o que a equipe vê e faz) |
| `dados.js` | **banco**: login, leitura, gravação, importação (testado sem navegador) |
| `painel.css` | visual |
| `../assets/js/supabase-config.js` | URL e chave **pública** do Supabase |

Ao alterar `painel.js`, `dados.js` ou `painel.css`, aumente o `?v=` correspondente em `index.html`
(hoje `?v=5`), senão o navegador da equipe pode usar a versão antiga em cache.

## Como o painel grava (leia antes de mexer em `painel.js`)

1. A tela trabalha com objetos em memória (`S.pessoas`, `S.ind`), no formato do painel
   (camelCase, datas `""` quando vazias).
2. Uma ação muda esses objetos e chama `fim("mensagem")` (ou `salva()`).
3. `dados.js` compara `S` com o **instantâneo** da última gravação e envia só o que mudou:
   `DELETE` para o que sumiu, `POST` para o que é novo, `PATCH` só com os **campos** alterados.
4. Se der certo, a janela fecha e a tela é redesenhada. Se der erro, o painel **recarrega do banco**
   e avisa ("Não foi possível salvar"), para ninguém trabalhar em cima de dado que não foi salvo.

Regras importantes:

- **Linhas novas usam `idTemp()` (id negativo).** O banco devolve o id real e `dados.js` troca na memória.
  Nunca crie ids positivos no navegador: colidiriam com os do banco (e com os que o formulário do site cria).
- **Formulários devolvem a promessa:** escreva `return fim("...")` dentro do `aoEnviar` de `janela()`.
  Sem o `return`, a janela não espera a gravação.
- **Telefone é obrigatório** para quem indicou e para o indicado (10–11 dígitos com DDD; o painel recusa antes de gravar e o banco também). Importações (arquivo ou dados antigos do navegador) pulam registros sem telefone válido e avisam quais.
- Telefones: no banco só dígitos; na tela são formatados (`(35) 99938-1046`). A tradução é do `dados.js`.
- Se criar um **campo novo** em `indicacoes` ou `pessoas`: coluna em `supabase/schema.sql` (e rodar no
  Supabase), lista `CAMPOS_I`/`CAMPOS_P` e tradução em `dados.js`, `normaliza()` em `painel.js`,
  e testes. Esquecer de um desses faz o campo não gravar ou não aparecer.
- **Atualização automática** a cada minuto e ao voltar para a aba. Ela não roda enquanto há janela
  aberta, gravação em andamento, demonstração ativa ou o foco está num campo de busca.
- **Demonstração** ("Ver com dados de exemplo"): só em memória, nunca vai ao banco.

## Telas e funções novas desta versão

- **Login** (`#entrar`) e **Sair**.
- **Atualizar** (link na Visão geral) e atualização automática.
- Selos **"Pelo site"** e **"Telefone já indicado"** (indicação repetida: vale a primeira) e contagem de
  indicações **"A contatar"** no menu.
- **Quem indica → pessoa → Excluir cadastro** e **indicação → Excluir**: atendem pedidos de exclusão (LGPD).
- **Ajustes:** baixar cópia (JSON), **importar** de arquivo (soma aos dados; não substitui), importar os
  dados antigos que a versão anterior guardava no navegador, e **apagar dados com mais de 12 meses**
  (chama `limpar_dados_antigos` no banco).
- Removidos: "Restaurar" (substituía tudo) e "Apagar tudo". Com um banco compartilhado seriam perigosos.

## Testes

```bash
node ferramentas/testes/dados_painel.test.js   # camada de dados contra um Supabase de mentira
node ferramentas/testes/painel_e2e.js          # painel num Chrome de verdade (login, criar, editar, excluir, sair)
```

O teste de ponta a ponta sobe servidores locais (portas 8801, 8802 e 9333), usa um Supabase falso e
**não toca no banco real**. Use `SHOTS=/pasta node ...` para salvar prints. Ele precisa do Google Chrome
(`CHROME=/caminho` se não for o caminho padrão do macOS).

Ele **não** cobre o banco real nem o login real: depois de mudanças em `dados.js` ou `schema.sql`, faça
também um teste manual com o login da equipe (entrar, criar uma indicação de teste, editar, apagar).

## Limitações conhecidas

- Login único: o painel não registra quem fez cada alteração.
- Duas pessoas editando a **mesma** indicação ao mesmo tempo: vale a última gravação *por campo*; não há aviso de conflito.
- O banco gratuito do Supabase pode pausar por inatividade e não tem backup (veja `docs/supabase.md`).
- A lista de serviços existe em três lugares (`painel.js`, `regras_indicacao.py`, `schema.sql`).
