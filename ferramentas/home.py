"""Monta a página inicial. As peças comuns ficam em layout.py. Chamado por gerar_paginas.py."""
from layout import (CIDADES, CONFIG, CONTATOS, DOMINIO, NOME_SITE, WA, _contato, botao, documento, esc, ic,
                    marca_dagua, telefone_visivel, titulo, url)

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

LIVRO_CAIXA = [
    ("user", "Imposto de Renda", "É a base para apurar o resultado da atividade rural na declaração."),
    ("trend", "Prejuízos", "Com a escrituração em dia, prejuízos podem ser compensados nos termos da lei."),
    ("filecheck", "Comprovação", "Cada lançamento fica ligado à nota ou ao recibo que o comprova."),
    ("chart", "Decisões", "Mostra quanto a propriedade recebe, gasta e investe."),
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

TITULO = "Contabilidade rural em Bom Repouso e Bueno Brandão | E&E"
DESCRICAO = ("E&E Contabilidade: contabilidade para produtor rural e agronegócio em Bom Repouso e Bueno Brandão (MG). "
             "Nota fiscal, Livro Caixa e Imposto de Renda.")


def dados_estruturados():
    """Só o que a própria página mostra. Falta confirmar endereço e horário de cada unidade (docs/seo.md)."""
    negocio = {
        "@context": "https://schema.org", "@type": "AccountingService", "@id": url("index.html") + "#escritorio",
        "name": NOME_SITE, "url": url("index.html"), "description": DESCRICAO,
        "logo": f"{DOMINIO}/imagens/web/logo.png", "image": f"{DOMINIO}/imagens/web/galeria-equipe-morango.jpg",
        "areaServed": [{"@type": "City", "name": c} for c in CIDADES],
        "location": [{"@type": "Place", "name": f"{NOME_SITE} - {c}", "address": {
            "@type": "PostalAddress", "addressLocality": c, "addressRegion": "MG", "addressCountry": "BR"}}
            for c in CIDADES],
        "knowsAbout": ["Contabilidade rural", "Nota fiscal do produtor rural", "Livro Caixa do produtor rural",
                       "Imposto de Renda do produtor rural", "Reforma Tributária", "Holding rural"],
    }
    if CONFIG.get("telefone"):
        negocio["telephone"] = CONFIG["telefone"]
    if CONFIG.get("email"):
        negocio["email"] = CONFIG["email"]
    if CONTATOS["instagram"]:
        negocio["sameAs"] = [CONTATOS["instagram"]]
    site = {"@context": "https://schema.org", "@type": "WebSite", "name": NOME_SITE, "url": url("index.html"),
            "inLanguage": "pt-BR"}
    return [negocio, site]


def render(artigos, topicos_atendimento, assuntos):
    """Devolve o HTML completo da home. `artigos` é o dicionário slug -> artigo."""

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

    corpo = f'''<section class="panel hero" id="inicio">
  <div class="panel-inner">
    <img class="hero-bg" src="imagens/web/hero.jpg" alt="Ilustração de um produtor rural em uma plantação de morangos no Sul de Minas" width="1774" height="887" fetchpriority="high">
    <div class="hero-head">
      <p class="eyebrow" data-intro>Contabilidade rural em Bom Repouso e Bueno Brandão</p>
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

<section class="panel light ledger" id="livro-caixa">
  <div class="panel-inner">
    <div class="split">
      <figure class="media media-bleed" data-rise>
        <img data-parallax src="imagens/web/svc-assessoria.jpg" alt="Ilustração de um produtor rural cuidando de uma plantação de morangos" loading="lazy">
        <figcaption class="glass-dark tag">Receitas, despesas<br>e investimentos</figcaption>
      </figure>
      <div class="split-text">
        <p class="eyebrow" data-rise>Livro Caixa do produtor rural</p>
        {titulo(["Quem produz", "precisa do", "Livro Caixa."])}
        <p data-rise>O Livro Caixa registra o que entra e o que sai da atividade rural. Sem ele em ordem, fica difícil comprovar despesas, declarar com segurança e saber se a safra deu resultado.</p>
        <p data-rise><strong>A E&amp;E faz o Livro Caixa do produtor rural.</strong> Você separa as notas e os recibos, e a equipe orienta o que precisa ser registrado. A forma de entrega depende do faturamento de cada produtor.</p>
        <div class="actions" data-rise>
          {botao("Quero fazer meu Livro Caixa", "?assunto=documentos#contato")}
          <a class="text-link" href="conteudos/imposto-de-renda-produtor-rural.html">Entenda no Imposto de Renda</a>
        </div>
      </div>
    </div>
    <ul class="highlights">{destaques(LIVRO_CAIXA)}</ul>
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
          <a data-wa data-contact="whatsapp" {_contato("whatsapp")}>{WA}<span>WhatsApp</span></a>
          <a data-contact="telefone" {_contato("telefone")}>{ic("phone")}<span>Telefone</span></a>
          <a data-contact="email" {_contato("email")}>{ic("mail")}<span>E-mail</span></a>
          <a data-contact="instagram" {_contato("instagram")}>{ic("insta")}<span>Instagram</span></a>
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
            <a class="btn btn-solid" id="atendimento-whatsapp" target="_blank" rel="noopener" aria-describedby="atendimento-nota"><span>Enviar pelo WhatsApp</span>{WA}</a>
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
            <p class="place">{ic("phone")} <span>Telefone e WhatsApp: <span style="white-space:nowrap">{telefone_visivel()}</span></span></p>
            <p class="place">{ic("mail")} {esc(CONFIG.get("email", ""))}</p>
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
</section>'''
    return documento(TITULO, DESCRICAO, corpo, "index.html", home=True, classe="home", ld=dados_estruturados())
