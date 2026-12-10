"""Páginas internas: lista de conteúdos, artigos e textos legais."""
import re
import unicodedata

from layout import DOMINIO, botao, documento, esc, ic, marca_dagua, titulo, trilha_ld, url

NOME = "E&E Contabilidade"
ROOT_ARTIGO = "../"

# Foto de cada guia (capa e cards).
IMAGENS = {
    "reforma-tributaria-produtor-rural": "reforma-bg.jpg",
    "cbs-ibs-agronegocio": "svc-gestao.jpg",
    "nota-fiscal-produtor-rural": "svc-nota-fiscal.jpg",
    "imposto-de-renda-produtor-rural": "svc-ir.jpg",
    "holding-rural-quando-faz-sentido": "svc-holding.jpg",
    "planejamento-tributario-agronegocio": "cta-bg.jpg",
}

# Título quebrado em linhas; a última aparece em tom mais claro, como na home.
LINHAS = {
    "reforma-tributaria-produtor-rural": ["Reforma Tributária:", "o que muda para o produtor rural?"],
    "cbs-ibs-agronegocio": ["CBS e IBS:", "como podem impactar o agronegócio?"],
    "nota-fiscal-produtor-rural": ["Nota Fiscal Rural:", "o que o produtor precisa saber?"],
    "imposto-de-renda-produtor-rural": ["Imposto de Renda", "do Produtor Rural"],
    "holding-rural-quando-faz-sentido": ["Holding Rural:", "quando faz sentido?"],
    "planejamento-tributario-agronegocio": ["Planejamento tributário", "no agronegócio"],
}

ASSUNTO_DO_ARTIGO = {
    "nota-fiscal-produtor-rural": "nota",
    "imposto-de-renda-produtor-rural": "documentos",
    "holding-rural-quando-faz-sentido": "tributos",
    "planejamento-tributario-agronegocio": "tributos",
    "cbs-ibs-agronegocio": "tributos",
    "reforma-tributaria-produtor-rural": "tributos",
}


def ancora(texto):
    simples = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", simples).strip("-")


def topo(linhas, rotulo, trilha, lead="", imagem="", root="", extra="", acoes=""):
    """Abertura escura das páginas internas. `acoes` é HTML opcional (botões) logo abaixo do resumo."""
    foto = (f'<img class="top-bg" src="{root}imagens/web/{imagem}" alt="" fetchpriority="high">' if imagem else "")
    resumo = f'<p class="top-lead" data-intro>{lead}</p>' if lead else ""
    botoes = f'<div class="actions" data-intro>{acoes}</div>' if acoes else ""
    caminho = " <span aria-hidden=\"true\">/</span> ".join(trilha)
    return f'''<section class="panel top {extra}" id="inicio">
  <div class="panel-inner">
    {foto}
    {marca_dagua("wm-top")}
    <div class="top-content">
      <nav class="breadcrumb" aria-label="Você está em" data-intro>{caminho}</nav>
      <p class="eyebrow" data-intro>{rotulo}</p>
      {titulo(linhas, "h1", "display")}
      {resumo}
      {botoes}
    </div>
  </div>
</section>'''


def cartao(a, root):
    """Card de guia usado na lista e em "Continue lendo"."""
    return (f'<li data-rise><a class="area guide" href="{root}conteudos/{a["slug"]}.html">'
            f'<img src="{root}imagens/web/{IMAGENS[a["slug"]]}" alt="" loading="lazy">'
            f'<span class="area-body"><small>{a["cat"]}</small><h3>{a["titulo"]}</h3><p>{a["desc"]}</p>'
            f'<span class="round" aria-hidden="true">{ic("arrow")}</span></span></a></li>')


def hub(artigos):
    root = "../"
    destaque = artigos[0]
    cards = "".join(cartao(a, root) for a in artigos)
    corpo = topo(["Informação", "para quem produz."], "Artigos e guias",
                 [f'<a href="{root}index.html">Início</a>', "Conteúdos"],
                 "Guias simples e diretos sobre Reforma Tributária, nota fiscal, imposto de renda e planejamento para a propriedade.",
                 "hero.jpg", root)
    corpo += f'''
<section class="panel light" id="destaque">
  <div class="panel-inner">
    <div class="split">
      <div class="split-text">
        {marca_dagua("wm-side")}
        <p class="eyebrow" data-rise>Comece por aqui</p>
        {titulo(["O que muda", "com a Reforma", "Tributária?"])}
        <p data-rise>{destaque["lead"]}</p>
        <div class="actions" data-rise>
          {botao("Ler o guia", f'{destaque["slug"]}.html')}
          <a class="text-link" href="#guias">Ver todos os guias</a>
        </div>
      </div>
      <figure class="media media-bleed" data-rise>
        <img data-parallax src="{root}imagens/web/{IMAGENS[destaque["slug"]]}" alt="Ilustração de uma plantação de morangos ao entardecer">
      </figure>
    </div>
  </div>
</section>

<section class="panel dark" id="guias">
  <div class="panel-inner">
    {marca_dagua("wm-center")}
    <p class="eyebrow" data-rise>Todos os guias</p>
    {titulo(["Escolha o assunto,", "leia no seu tempo."])}
    <ul class="guide-grid">{cards}</ul>
  </div>
</section>

<section class="panel light" id="conversa">
  <div class="panel-inner">
    <div class="split">
      <div class="split-text">
        {marca_dagua("wm-side")}
        <p class="eyebrow" data-rise>Ficou com dúvida?</p>
        {titulo(["Leve a pergunta", "para a equipe."])}
        <p data-rise>Cada propriedade tem uma rotina. Conte o que você precisa resolver e prepare a primeira conversa.</p>
        <div class="actions" data-rise>{botao("Preparar atendimento", f"{root}index.html?assunto=geral#contato")}</div>
      </div>
      <figure class="media media-about" data-rise>
        <img data-parallax src="{root}imagens/web/sobre-equipe.jpg" alt="Sócias da E&amp;E Contabilidade no escritório" loading="lazy">
      </figure>
    </div>
  </div>
</section>'''
    return documento(f"Guias de contabilidade para produtor rural | {NOME}",
                     "Guias da E&E Contabilidade, de Bom Repouso e Bueno Brandão (MG): nota fiscal rural, Imposto de Renda, Reforma Tributária e holding.",
                     corpo, "conteudos/index.html", root, atual="Conteúdos", classe="inner",
                     ld=[trilha_ld([("Início", "index.html"), ("Conteúdos", "conteudos/index.html")])])


def leitura(blocos, indice, lateral=""):
    """Texto corrido com sumário ao lado."""
    itens = "".join(f'<li><a href="#{ancora(t)}">{t}</a></li>' for t in indice)
    return f'''<section class="panel light flow" id="texto">
  <div class="panel-inner">
    <div class="reading">
      <aside>
        <nav aria-label="Neste texto"><p class="eyebrow">Neste texto</p><ol class="toc">{itens}</ol></nav>
        {lateral}
      </aside>
      <article class="prose">{blocos}</article>
    </div>
  </div>
</section>'''


def artigo(a, por_slug):
    root = ROOT_ARTIGO
    blocos = '<p class="notice">Conteúdo informativo, sem caráter de consultoria individual. <span class="todo">[TODO: revisão técnica pela equipe E&amp;E antes da publicação]</span></p>'
    indice = []
    blocos += f'<p data-rise><strong>Em resumo:</strong> {a["resumo"]}</p>'
    for tipo, val in a["corpo"]:
        if tipo == "h2":
            indice.append(val)
            blocos += f'<h2 id="{ancora(val)}" data-rise>{val}</h2>'
        elif tipo == "p":
            blocos += f"<p data-rise>{val}</p>"
        else:
            blocos += "<ul data-rise>" + "".join(f"<li>{i}</li>" for i in val) + "</ul>"
    if a.get("fontes"):
        indice.append("Fontes oficiais")
        blocos += ('<h2 id="fontes-oficiais" data-rise>Fontes oficiais</h2><ul data-rise>'
                   + "".join(f'<li><a href="{u}" rel="noopener">{n}</a></li>' for n, u in a["fontes"]) + "</ul>")
    preparar = f'{root}index.html?assunto={ASSUNTO_DO_ARTIGO.get(a["slug"], "geral")}#contato'
    lateral = (f'<div class="aside-cta"><h2>Vamos conversar sobre a sua propriedade?</h2>'
               f'{botao("Preparar atendimento", preparar, "btn-light")}'
               f'<p>A {NOME} atende produtores rurais em <a href="{root}index.html#contato">Bom Repouso e Bueno Brandão (MG)</a>.</p></div>')
    relacionados = "".join(cartao(por_slug[s], root) for s in a["rel"])

    corpo = topo(LINHAS[a["slug"]], a["cat"],
                 [f'<a href="{root}index.html">Início</a>', f'<a href="{root}conteudos/index.html">Conteúdos</a>', a["cat"]],
                 a["lead"], IMAGENS[a["slug"]], root, "top-article")
    corpo += leitura(blocos, indice, lateral)
    corpo += f'''
<section class="panel dark flow" id="continue">
  <div class="panel-inner">
    {marca_dagua("wm-center")}
    <div class="related">
      <div>
        <p class="eyebrow" data-rise>Mais guias</p>
        {titulo(["Continue", "lendo."])}
        <div class="actions" data-rise>
          {botao("Ver todos os guias", "index.html", "btn-light")}
        </div>
      </div>
      <ul class="guide-grid two">{relacionados}</ul>
    </div>
  </div>
</section>'''
    arquivo = f'conteudos/{a["slug"]}.html'
    imagem = f'imagens/web/{IMAGENS[a["slug"]]}'
    empresa = {"@type": "Organization", "name": NOME, "url": url("index.html")}
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["titulo"], "description": a["desc"],
           "inLanguage": "pt-BR", "mainEntityOfPage": url(arquivo), "image": f"{DOMINIO}/{imagem}",
           "author": empresa, "publisher": empresa},
          trilha_ld([("Início", "index.html"), ("Conteúdos", "conteudos/index.html"), (a["cat"], arquivo)])]
    return documento(f'{a["seo"]} | E&E', a["desc"], corpo, arquivo, root, atual="Conteúdos", classe="inner",
                     ld=ld, tipo="article", imagem=imagem)


def legal(arquivo, nome_pagina, descricao, secoes):
    blocos = '<p class="notice"><span class="todo">[TODO: texto provisório — revisar com assessoria jurídica e completar dados da empresa antes de publicar]</span></p>'
    for t, p in secoes:
        blocos += f'<h2 id="{ancora(t)}" data-rise>{esc(t)}</h2><div data-rise>{p}</div>'
    linhas = {"privacidade.html": ["Política de", "Privacidade"], "termos.html": ["Termos", "de Uso"]}[arquivo]
    corpo = topo(linhas, "Informações legais", ['<a href="index.html">Início</a>', nome_pagina], extra="top-short")
    corpo += leitura(blocos, [t for t, _ in secoes])
    # Texto provisório (TODO jurídico): fora da busca até a revisão. Veja docs/seo.md.
    return documento(f"{nome_pagina} | {NOME}", descricao, corpo, arquivo, classe="inner", indexar=False)


def nao_encontrada():
    """404.html: sem ela o Cloudflare Pages responde a home para qualquer endereço (duplicata).
    Caminhos começam em "/" porque a página aparece em qualquer profundidade."""
    corpo = topo(["Página não", "encontrada."], "Erro 404", ['<a href="/index.html">Início</a>', "Erro 404"],
                 "O endereço pode ter mudado. Volte ao início ou escolha um guia.", root="/", extra="top-short",
                 acoes=botao("Ir para o início", "/index.html", "btn-light")
                 + '<a class="text-link" href="/conteudos/index.html">Ver os guias</a>')
    return documento(f"Página não encontrada | {NOME}", "Página não encontrada.", corpo, "404.html", "/",
                     classe="inner", indexar=False)
