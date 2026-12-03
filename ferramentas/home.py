"""Monta a página inicial (layout "cinematográfico").

A home tem CSS e JS próprios (assets/css/home.css e assets/js/home.js).
As demais páginas continuam usando assets/css/style.css.
Chamado por gerar_paginas.py.
"""
import html

# (chave, nome curto, nome completo, descrição, ícone, imagem, link, rótulo do link)
SERVICOS = [
    ("assessoria", "Assessoria rural", "Assessoria ao Produtor Rural",
     "Organização de documentos, acompanhamento de obrigações e apoio nas decisões da propriedade.",
     "sprout", "svc-assessoria.jpg", "#assessoria", "Como acompanhamos"),
    ("nota", "Nota fiscal", "Nota Fiscal Rural",
     "Orientação para emitir notas e organizar os documentos das vendas.",
     "file", "svc-nota-fiscal.jpg", "conteudos/nota-fiscal-produtor-rural.html", "Ler o guia"),
    ("tributos", "Gestão tributária", "Gestão Tributária",
     "Apoio para entender os tributos da atividade e se preparar para mudanças nas regras.",
     "chart", "svc-gestao.jpg", "conteudos/planejamento-tributario-agronegocio.html", "Ler o guia"),
    ("ir", "Imposto de Renda", "Imposto de Renda",
     "Orientação para organizar receitas, despesas e os documentos da atividade rural.",
     "user", "svc-ir.jpg", "conteudos/imposto-de-renda-produtor-rural.html", "Ler o guia"),
    ("holding", "Holding rural", "Holding Rural",
     "Análise de quando uma holding pode ajudar a organizar o patrimônio e a sucessão familiar.",
     "home", "svc-holding.jpg", "conteudos/holding-rural-quando-faz-sentido.html", "Ler o guia"),
    ("certificado", "Certificado digital", "Certificado Digital",
     "Orientação sobre o certificado usado para assinar documentos e acessar serviços digitais.",
     "lock", "svc-certificado.jpg", "?assunto=certificado#contato", "Preparar atendimento"),
]

REFORMA = [
    ("percent", "CBS e IBS", "Entenda como os novos tributos podem impactar sua atividade."),
    ("clipboard", "Obrigações fiscais", "Prepare sua propriedade para as mudanças."),
    ("trend", "Planejamento", "Antecipe impactos e organize sua operação."),
    ("compass", "Acompanhamento", "Conte com orientação durante a transição."),
]

BENEFICIOS = [
    ("filecheck", "Emita pelo celular", "Prepare a nota da venda mesmo longe do escritório."),
    ("folder", "Organize as emissões", "Mantenha à mão as informações das notas da propriedade."),
    ("headset", "Fale com a equipe", "Tire dúvidas sobre o primeiro acesso ou uma emissão."),
]

ARTIGOS_DESTAQUE = [
    ("reforma-tributaria-produtor-rural", "reforma-bg.jpg"),
    ("nota-fiscal-produtor-rural", "svc-nota-fiscal.jpg"),
    ("imposto-de-renda-produtor-rural", "svc-ir.jpg"),
    ("holding-rural-quando-faz-sentido", "svc-holding.jpg"),
]

GALERIA = [
    ("galeria-equipe-morango.jpg", "Equipe da E&E em frente à escultura de morango"),
    ("galeria-escritorio.jpg", "Sala de reuniões da E&E Contabilidade"),
    ("galeria-socias-morango.jpg", "Sócias da E&E na escultura de morango"),
]

MENU = [("Início", "#inicio"), ("Sobre", "#sobre"), ("Serviços", "#servicos"), ("Reforma", "#reforma"),
        ("Aplicativo", "#aplicativo"), ("Conteúdos", "#conteudos"), ("Contato", "#contato")]

TITULO = "Contabilidade para Produtor Rural em Bom Repouso - MG | E&E Contabilidade"
DESCRICAO = ("Contabilidade rural e para o agronegócio em Bom Repouso - MG e Sul de Minas. Assessoria ao produtor "
             "rural, nota fiscal, imposto de renda, holding rural e Reforma Tributária.")


def esc(texto):
    return html.escape(texto, quote=True)


def render(ic, wa, sprite, artigos, topicos_atendimento, assuntos):
    """Devolve o HTML completo da home. `artigos` é o dicionário slug -> artigo."""

    def titulo(linhas, tag="h2", classe="title"):
        spans = "".join(f'<span class="line"><span>{linha}</span></span> ' for linha in linhas)
        return f'<{tag} class="{classe}">{spans.strip()}</{tag}>'

    def botao(texto, href, classe="btn-solid"):
        return f'<a class="btn {classe}" href="{href}"><span>{texto}</span>{ic("arrow")}</a>'

    def marca_dagua(classe=""):
        return (f'<svg class="watermark {classe}" viewBox="0 0 400 400" aria-hidden="true">'
                '<g class="ring ring-a"><circle cx="200" cy="200" r="192" stroke-dasharray="420 90 260 60"/></g>'
                '<g class="ring ring-b"><circle cx="200" cy="200" r="170" stroke-dasharray="180 70 520 90"/></g>'
                '<text x="200" y="252">E&amp;E</text></svg>')

    def marca():
        return ('<a class="brand" href="#inicio" aria-label="E&amp;E Contabilidade — início">'
                '<img src="imagens/web/logo.png" alt="" width="640" height="457">'
                '<span><b>E&amp;E</b><small>Contabilidade</small></span></a>')

    menu = "".join(f'<li><a href="{href}">{nome}</a></li>' for nome, href in MENU)

    chips = "".join(
        f'<button type="button" class="chip" aria-pressed="{"true" if i == 0 else "false"}" data-slide="{i}">{curto}</button>'
        for i, (_, curto, *_resto) in enumerate(SERVICOS))
    textos = "".join(
        f'<p class="slide-text{" on" if i == 0 else ""}" data-slide="{i}">{desc}</p>'
        for i, (_, _c, _n, desc, *_r) in enumerate(SERVICOS))
    cartoes = "".join(
        f'<a class="slide-card{" on" if i == 0 else ""}" data-slide="{i}" href="{href}">'
        f'<img src="imagens/web/{img}" alt="" width="900" height="560">'
        f'<span><strong>{nome}</strong><em>{rotulo}</em><i class="meter"><i></i></i><small>Sul de Minas</small></span></a>'
        for i, (_, _c, nome, _d, _i, img, href, rotulo) in enumerate(SERVICOS))

    cards_servico = "".join(
        f'<li data-rise><a class="area" href="{href}">'
        f'<img src="imagens/web/{img}" alt="" width="900" height="560" loading="lazy">'
        f'<span class="area-body">{ic(icone)}<h3>{nome}</h3><p>{desc}</p>'
        f'<span class="round" aria-hidden="true">{ic("arrow")}</span><span class="sr-only">{rotulo}</span></span></a></li>'
        for _, _c, nome, desc, icone, img, href, rotulo in SERVICOS)

    def destaques(lista):
        return "".join(
            f'<li data-rise><span class="tile">{ic(icone)}</span><div><h3>{t}</h3><p>{d}</p></div></li>'
            for icone, t, d in lista)

    posts = "".join(
        f'<li data-rise><a class="post" href="conteudos/{slug}.html">'
        f'<img src="imagens/web/{img}" alt="" width="900" height="560" loading="lazy">'
        f'<span class="post-body"><small>{artigos[slug]["cat"]}</small><strong>{artigos[slug]["titulo"]}</strong>'
        f'<span class="round" aria-hidden="true">{ic("arrow")}</span></span></a></li>'
        for slug, img in ARTIGOS_DESTAQUE)

    galeria = "".join(
        f'<li data-rise><a href="imagens/web/{arq}" aria-label="Ampliar foto: {esc(legenda)}">'
        f'<img src="imagens/web/{arq}" alt="{esc(legenda)}" loading="lazy" width="600" height="450"></a></li>'
        for arq, legenda in GALERIA)

    topicos = "".join(
        f'<label class="contact-topic"><input type="radio" name="topico" value="{key}"'
        f' data-message="{esc(message)}" data-tip="{esc(tip)}">'
        f'<span>{ic(icone)} {rotulo}</span></label>'
        for key, rotulo, icone, message, tip in topicos_atendimento)
    opcoes = "".join(f"<option>{a}</option>" for a in assuntos)

    links_servicos = "".join(f'<li><a href="{href}">{nome}</a></li>' for _, _c, nome, _d, _i, _m, href, _r in SERVICOS)

    ld = ('{"@context":"https://schema.org","@type":"AccountingService","name":"E&E Contabilidade",'
          '"description":"Contabilidade para produtor rural e agronegócio em Bom Repouso - MG.",'
          '"address":{"@type":"PostalAddress","addressLocality":"Bom Repouso","addressRegion":"MG","addressCountry":"BR"},'
          '"areaServed":["Bom Repouso","Sul de Minas"],"knowsAbout":["Contabilidade rural","Reforma Tributária",'
          '"Nota fiscal do produtor rural","Imposto de Renda do produtor rural","Holding rural"]}')

    return f'''<!doctype html>
<html lang="pt-BR" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(TITULO)}</title>
<meta name="description" content="{esc(DESCRICAO)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{esc(TITULO)}">
<meta property="og:description" content="{esc(DESCRICAO)}">
<meta property="og:image" content="imagens/web/hero.jpg">
<meta name="theme-color" content="#10231d">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Baskervville&family=Red+Hat+Display:wght@500;600;700&family=Red+Hat+Text:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/home.css">
<script type="application/ld+json">{ld}</script>
</head>
<body class="home">
<a class="skip-link" href="#conteudo-principal">Ir para o conteúdo</a>
{sprite}
<header class="site-header">
  {marca()}
  <nav class="main-nav" id="menu" aria-label="Principal"><ul>{menu}</ul></nav>
  <div class="header-side">
    {botao("Iniciar atendimento", "#contato", "btn-light header-cta")}
    <button class="nav-toggle" aria-expanded="false" aria-controls="menu" aria-label="Abrir menu">{ic("menu")}</button>
  </div>
</header>

<main id="conteudo-principal">

<section class="panel hero" id="inicio">
  <div class="panel-inner">
    <img class="hero-bg" src="imagens/web/hero.jpg" alt="Ilustração de um produtor rural em uma plantação de morangos no Sul de Minas" width="1774" height="887" fetchpriority="high">
    <div class="hero-head">
      <p class="eyebrow" data-intro>Contabilidade rural no Sul de Minas</p>
      {titulo(["Contabilidade", "que entende", "o campo."], "h1", "display")}
    </div>
    <div class="hero-side" data-intro>
      <div class="slide-texts" aria-live="polite">{textos}</div>
      <div class="slider-nav">
        <button type="button" data-step="-1" aria-label="Serviço anterior">‹</button>
        <span class="slide-current">01</span>
        <span class="track" aria-hidden="true"><i></i></span>
        <span>{len(SERVICOS):02d}</span>
        <button type="button" data-step="1" aria-label="Próximo serviço">›</button>
      </div>
    </div>
    <div class="chips" role="group" aria-label="Escolha um serviço" data-intro>{chips}</div>
    <div class="slide-cards" data-intro>{cartoes}</div>
  </div>
</section>

<section class="panel light about" id="sobre">
  <div class="panel-inner">
    {marca_dagua("wm-center")}
    <div class="split">
      <div class="split-text">
        <p class="eyebrow" data-rise>Quem somos</p>
        {titulo(["Contabilidade", "de quem conhece", "a roça."])}
        <p data-rise>A E&amp;E atende produtores rurais e empresas do agronegócio a partir de Bom Repouso e Bueno Brandão. A equipe ajuda a organizar a rotina contábil e a entender as obrigações fiscais da propriedade.</p>
        <p id="assessoria" data-rise>O acompanhamento parte da sua rotina de produção e de venda: o que precisa ser feito, que documentos separar e quais decisões tributárias merecem atenção antes dos prazos.</p>
        <div class="actions" data-rise>
          {botao("Falar com a equipe", "#contato")}
          <a class="text-link" href="#equipe">Conheça quem atende você</a>
        </div>
      </div>
      <figure class="media media-about" data-rise>
        <img data-parallax src="imagens/web/sobre-equipe.jpg" alt="Sócias da E&amp;E Contabilidade no escritório" width="1600" height="1066" loading="lazy">
        <dl class="glass stats">
          <div><dd data-count="{len(SERVICOS)}">{len(SERVICOS)}</dd><dt>frentes de atendimento</dt></div>
          <div><dd data-count="2">2</dd><dt>escritórios no Sul de Minas</dt></div>
          <div><dd class="stat-word">Produtor rural</dd><dt>e empresas do agro</dt></div>
        </dl>
      </figure>
    </div>
  </div>
</section>

<section class="panel dark areas" id="servicos">
  <div class="panel-inner">
    {marca_dagua("wm-center")}
    <div class="areas-head">
      <div>
        <p class="eyebrow" data-rise>Serviços</p>
        {titulo(["Do bloco de notas", "à sucessão."])}
      </div>
      <p class="areas-intro" data-rise>Orientação para o que precisa resolver agora e para as decisões que exigem planejamento.</p>
      <p class="areas-note" data-rise>Para quem produz<br>e vende no campo</p>
    </div>
    <ul class="area-list">{cards_servico}</ul>
    <div class="actions" data-rise>
      {botao("Falar com a equipe", "#contato", "btn-light")}
      <a class="text-link" href="?assunto=geral#contato">Não sabe qual é o seu caso? Prepare a pergunta</a>
    </div>
  </div>
</section>

<section class="panel light feature" id="reforma">
  <div class="panel-inner">
    <div class="split">
      <div class="split-text">
        <p class="eyebrow" data-rise>Reforma Tributária</p>
        {titulo(["O agro está", "mudando. Prepare", "sua propriedade."])}
        <p data-rise>Mudanças nos tributos afetam decisões sobre compras, vendas e organização da propriedade. Os guias da E&amp;E ajudam a identificar o que merece uma conversa com a sua contadora.</p>
        <div class="actions" data-rise>
          {botao("Ler o guia da Reforma", "conteudos/reforma-tributaria-produtor-rural.html")}
          <a class="text-link" href="conteudos/cbs-ibs-agronegocio.html">Entenda CBS e IBS</a>
        </div>
      </div>
      <figure class="media media-bleed" data-rise>
        <img data-parallax src="imagens/web/cta-bg.jpg" alt="Ilustração de mãos colhendo morangos" width="836" height="641" loading="lazy">
        <dl class="glass-dark figures">
          <div><dt>Tributos atuais substituídos</dt><dd><span data-count="4">4</span><small>PIS, Cofins, ICMS e ISS</small></dd></div>
          <div><dt>Novos tributos</dt><dd><span data-count="2">2</span><small>CBS e IBS</small></dd></div>
          <div><dt>Transição até</dt><dd><span data-count="2033" data-from="2025">2033</span></dd></div>
        </dl>
      </figure>
    </div>
    <ul class="highlights">{destaques(REFORMA)}</ul>
  </div>
</section>

<section class="panel light team" id="equipe">
  <div class="panel-inner">
    <div class="split">
      <div class="split-text">
        {marca_dagua("wm-side")}
        <p class="eyebrow" data-rise>Nossa equipe</p>
        {titulo(["Quem atende", "conhece o", "seu campo."])}
        <p data-rise>Você conversa com uma equipe que explica o que precisa ser feito em linguagem direta, da primeira dúvida até a entrega da obrigação.</p>
        <div class="actions" data-rise>{botao("Falar com a equipe", "#contato")}</div>
        <ul class="galeria">{galeria}</ul>
      </div>
      <figure class="media media-team" data-rise>
        <img data-parallax src="imagens/web/galeria-equipe-morango.jpg" alt="Equipe da E&amp;E em frente à escultura de morango" width="1800" height="1350" loading="lazy">
        <figcaption class="duo">
          <span class="glass"><strong>Bom Repouso</strong>Escritório da E&amp;E em Bom Repouso, MG.</span>
          <span class="glass"><strong>Bueno Brandão</strong>Escritório da E&amp;E em Bueno Brandão, MG.</span>
        </figcaption>
      </figure>
    </div>
    <dialog class="photo-dialog" aria-labelledby="photo-caption">
      <form method="dialog"><button autofocus class="btn btn-light">Fechar</button></form>
      <figure><img src="imagens/web/galeria-equipe-morango.jpg" alt="" loading="lazy"><figcaption id="photo-caption"></figcaption></figure>
    </dialog>
  </div>
</section>

<section class="panel light app" id="aplicativo">
  <div class="panel-inner">
    <div class="split">
      <div class="split-text">
        {marca_dagua("wm-side")}
        <p class="eyebrow" data-rise>Aplicativo E&amp;E</p>
        {titulo(["Nota fiscal rural", "na palma", "da mão."])}
        <p data-rise>O aplicativo leva a rotina da nota fiscal rural para o celular, inclusive quando a venda acontece longe do escritório.</p>
        <div class="actions" data-rise>{botao("Quero usar o aplicativo", "?assunto=app#contato")}</div>
      </div>
      <figure class="media media-app" data-rise>
        <img data-parallax src="imagens/web/app-em-uso.webp" alt="Ilustração de uma mão segurando um celular com a tela de acesso do aplicativo E&amp;E" width="1120" height="1400" loading="lazy">
        <figcaption class="glass-dark tag">Tela de acesso<br>do aplicativo</figcaption>
      </figure>
    </div>
    <ul class="highlights three">{destaques(BENEFICIOS)}</ul>
  </div>
</section>

<section class="panel light library" id="conteudos">
  <div class="panel-inner">
    <div class="split">
      <div class="split-text">
        {marca_dagua("wm-side")}
        <p class="eyebrow" data-rise>Conteúdos</p>
        {titulo(["Guias para", "decidir antes", "do prazo."])}
        <p data-rise>Guias simples sobre Reforma Tributária, nota fiscal, imposto de renda e planejamento da propriedade.</p>
        <div class="actions" data-rise>{botao("Ver todos os guias", "conteudos/index.html")}</div>
      </div>
      <figure class="media media-bleed media-short" data-rise>
        <img data-parallax src="imagens/web/reforma-bg.jpg" alt="Ilustração de uma plantação de morangos ao entardecer" width="1774" height="457" loading="lazy">
      </figure>
    </div>
    <p class="eyebrow list-label" data-rise>Guias em destaque</p>
    <ul class="posts">{posts}</ul>
  </div>
</section>

<section class="panel light contact" id="contato">
  <div class="panel-inner">
    {marca_dagua("wm-center")}
    <div class="split">
      <div class="split-text">
        <p class="eyebrow" data-rise>Contato</p>
        {titulo(["Vamos conversar", "sobre a sua", "propriedade?"])}
        <p data-rise>Escolha o assunto. O site ajuda a organizar as informações para a primeira conversa com a equipe.</p>
        <div class="contato-cards">
          <a data-wa data-contact="whatsapp" hidden>{wa}<span>WhatsApp</span></a>
          <a data-contact="telefone" hidden>{ic("phone")}<span>Telefone</span></a>
          <a data-contact="email" hidden>{ic("mail")}<span>E-mail</span></a>
          <a data-contact="instagram" hidden>{ic("insta")}<span>Instagram</span></a>
        </div>
        <div class="contact-guide" id="atendimento" hidden>
          <fieldset>
            <legend>Como podemos ajudar?</legend>
            <div class="contact-topics">{topicos}</div>
          </fieldset>
          <div class="contact-result" id="atendimento-resultado" hidden>
            <div class="contact-tip" aria-live="polite">
              <h3>Antes de conversar</h3>
              <p id="atendimento-dica"></p>
            </div>
            <div class="field">
              <label for="atendimento-municipio">Município da propriedade <span>(opcional)</span></label>
              <input id="atendimento-municipio" type="text" maxlength="80" placeholder="Ex. Bom Repouso, MG">
            </div>
            <div class="field">
              <label for="atendimento-mensagem">Mensagem preparada</label>
              <textarea id="atendimento-mensagem" rows="3" readonly></textarea>
            </div>
            <a class="btn btn-solid" id="atendimento-whatsapp" target="_blank" rel="noopener" aria-describedby="atendimento-nota"><span>Enviar pelo WhatsApp</span>{wa}</a>
            <p class="contact-note" id="atendimento-nota"></p>
          </div>
        </div>
        <details class="contact-email" id="atendimento-email" hidden>
          <summary>Prefiro enviar pelo site</summary>
          <form id="form-contato" novalidate hidden>
            <h3>Envie uma mensagem</h3>
            <div class="field"><label for="f-nome">Nome</label><input id="f-nome" name="nome" autocomplete="name" required></div>
            <div class="field"><label for="f-tel">Telefone / WhatsApp</label><input id="f-tel" name="telefone" type="tel" autocomplete="tel" required></div>
            <div class="field"><label for="f-mail">E-mail</label><input id="f-mail" name="email" type="email" autocomplete="email" required></div>
            <div class="field"><label for="f-assunto">Assunto</label><select id="f-assunto" name="assunto" required><option value="" disabled selected>Selecione</option>{opcoes}</select></div>
            <div class="field"><label for="f-msg">Como podemos ajudar?</label><textarea id="f-msg" name="mensagem"></textarea></div>
            <label class="check"><input type="checkbox" name="lgpd" required><span>Concordo com o tratamento dos meus dados para retorno do contato, conforme a <a href="privacidade.html">Política de Privacidade</a> (LGPD).</span></label>
            <button class="btn btn-solid" type="submit">Enviar mensagem</button>
            <p class="form-status" role="status"></p>
          </form>
        </details>
      </div>
      <div class="contact-visual">
        <figure class="media media-bleed" data-rise>
          <img data-parallax src="imagens/web/contato-bg.jpg" alt="Interior do escritório da E&amp;E Contabilidade" width="1200" height="795" loading="lazy">
        </figure>
        <div class="location" data-rise>
          <div>
            <p class="eyebrow">Onde estamos</p>
            <h3>Dois escritórios no Sul de Minas.</h3>
            <p class="place">{ic("pin")} Bom Repouso, MG</p>
            <p class="place">{ic("pin")} Bueno Brandão, MG</p>
            <a class="pill" href="https://www.google.com/maps/search/?api=1&amp;query=E%26E+Contabilidade+Bom+Repouso+MG" target="_blank" rel="noopener">Ver no mapa {ic("arrow")}</a>
          </div>
          <svg class="map" viewBox="0 0 200 220" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
            <path class="road" d="M-10 52 L210 14 M-10 118 L210 82 M-10 188 L210 150 M44 -10 L92 230 M130 -10 L176 230"/>
            <g class="marker" transform="translate(112 96)"><ellipse cy="24" rx="16" ry="5"/><path d="M0 22C-9 10-15 3-15-6a15 15 0 1 1 30 0c0 9-6 16-15 28Z"/><circle cy="-6" r="5"/></g>
          </svg>
        </div>
      </div>
    </div>
  </div>
</section>
</main>

<footer class="site-footer">
  {marca_dagua("wm-footer")}
  <div class="footer-top">
    {marca()}
    <p>Você cuida da produção.<br>A E&amp;E ajuda a cuidar do resto.</p>
    {botao("Iniciar atendimento", "#contato", "btn-light")}
  </div>
  <div class="footer-cols">
    <div><h2>E&amp;E</h2><ul><li><a href="#sobre">Quem somos</a></li><li><a href="#equipe">Equipe</a></li><li><a href="#aplicativo">Aplicativo</a></li><li><a href="conteudos/index.html">Conteúdos</a></li></ul></div>
    <div><h2>Serviços</h2><ul>{links_servicos}</ul></div>
    <div><h2>Informação</h2><ul><li><a href="#reforma">Reforma Tributária</a></li><li><a href="privacidade.html">Política de Privacidade</a></li><li><a href="termos.html">Termos de Uso</a></li></ul></div>
    <div><h2>Escritórios</h2><ul><li>Bom Repouso - MG</li><li>Bueno Brandão - MG</li></ul></div>
  </div>
  <div class="footer-bottom">
    <span>© <span id="ano">2026</span> E&amp;E Contabilidade. Todos os direitos reservados.</span>
    <a class="to-top" href="#inicio">Voltar ao topo <span class="round" aria-hidden="true">↑</span></a>
  </div>
</footer>
<a class="wa-float" hidden data-wa href="#contato" aria-label="Falar pelo WhatsApp">{wa}</a>
<script src="assets/vendor/gsap.min.js"></script>
<script src="assets/vendor/lenis.min.js"></script>
<script src="assets/js/site.js"></script>
<script src="assets/js/home.js"></script>
<script>document.getElementById("ano").textContent = new Date().getFullYear();</script>
</body>
</html>
'''
