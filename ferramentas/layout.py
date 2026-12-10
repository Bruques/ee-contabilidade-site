"""Peças comuns a todas as páginas: ícones, cabeçalho, rodapé e <head>."""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

# Domínio definitivo (sem www). Canônicas, sitemap e dados estruturados saem daqui. Veja docs/seo.md.
DOMINIO = "https://eecontabil.com.br"
NOME_SITE = "E&E Contabilidade"
CIDADES = ("Bom Repouso", "Bueno Brandão")
IMAGEM_PADRAO = "imagens/web/hero.jpg"


def _config_do_site():
    """Contatos públicos, lidos do CONFIG de assets/js/site.js (fonte única) para saírem já no HTML."""
    js = (Path(__file__).resolve().parent.parent / "assets/js/site.js").read_text(encoding="utf-8")
    bloco = js[js.index("const CONFIG = {"):js.index("\n};")]
    return dict(re.findall(r'^\s*(\w+):\s*"([^"]*)"', bloco, re.M))


CONFIG = _config_do_site()
CONTATOS = {
    "whatsapp": (f'https://wa.me/{CONFIG["whatsapp"]}?text={quote(CONFIG["mensagemWhatsapp"], safe="")}'
                 if CONFIG.get("whatsapp") else ""),
    "telefone": ("tel:" + re.sub(r"[^+\d]", "", CONFIG["telefone"])) if CONFIG.get("telefone") else "",
    "email": ("mailto:" + CONFIG["email"]) if CONFIG.get("email") else "",
    "instagram": CONFIG.get("instagram", ""),
}


def telefone_visivel():
    d = re.sub(r"\D", "", CONFIG.get("telefone", ""))
    d = d[2:] if len(d) > 11 and d.startswith("55") else d
    return f"({d[:2]}) {d[2:-4]}-{d[-4:]}" if d else ""


def url(caminho):
    """URL canônica de um arquivo gerado: sem index.html e sem .html (é como o Cloudflare Pages serve)."""
    caminho = re.sub(r"(^|/)index\.html$", r"\1", caminho)
    return f"{DOMINIO}/{re.sub(r'[.]html$', '', caminho)}"


def ld_json(dados):
    return ('<script type="application/ld+json">'
            + json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c") + "</script>")


def trilha_ld(itens):
    """BreadcrumbList com os mesmos nomes da trilha visível. itens: [(nome, arquivo)]."""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": nome, "item": url(arquivo)}
        for n, (nome, arquivo) in enumerate(itens, 1)]}


def _contato(chave):
    """Atributos de um link de contato: com destino já no HTML quando o dado existe; senão, escondido."""
    destino = CONTATOS[chave]
    if not destino:
        return "hidden"
    nova_aba = ' target="_blank" rel="noopener"' if destino.startswith("http") else ""
    return f'href="{esc(destino)}"{nova_aba}'

# ---------------------------------------------------------------- ícones
ICONES = {
    "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "sprout": '<path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/><path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2z"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
    "filecheck": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="m9 15 2 2 4-4"/>',
    "chart": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "user": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "home": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "lock": '<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "book": '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    "mountain": '<path d="m8 3 4 8 5-5 5 15H2L8 3z"/>',
    "trend": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "phone-app": '<rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/>',
    "folder": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "headset": '<path d="M3 11h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-5Zm0 0a9 9 0 1 1 18 0m0 0v5a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3Z"/><path d="M21 16v2a4 4 0 0 1-4 4h-5"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z"/>',
    "percent": '<line x1="19" x2="5" y1="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    "clipboard": '<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M12 11h4"/><path d="M12 16h4"/><path d="M8 11h.01"/><path d="M8 16h.01"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "insta": '<rect width="20" height="20" x="2" y="2" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "image": '<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.09-3.09a2 2 0 0 0-2.82 0L6 21"/>',
}
WHATSAPP = ('<path class="icon-fill" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>')

SPRITE = ('<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">'
          + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONES.items())
          + f'<symbol id="i-wa" viewBox="0 0 24 24">{WHATSAPP}</symbol></svg>')


def ic(nome, extra=""):
    return f'<svg class="icon {extra}" aria-hidden="true"><use href="#i-{nome}"/></svg>'


WA = '<svg class="icon icon-fill" aria-hidden="true"><use href="#i-wa"/></svg>'



def ic(nome, extra=""):
    return f'<svg class="icon {extra}" aria-hidden="true"><use href="#i-{nome}"/></svg>'


WA = '<svg class="icon icon-fill" aria-hidden="true"><use href="#i-wa"/></svg>'


def esc(texto):
    return html.escape(texto, quote=True)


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


def marca(root="", home=False):
    return (f'<a class="brand" href="{link("#inicio", root, home)}" aria-label="E&amp;E Contabilidade — início">'
            f'<img src="{root}imagens/web/logo.png" alt="" width="640" height="457">'
            '<span><b>E&amp;E</b><small>Contabilidade</small></span></a>')


def link(href, root="", home=False):
    """Resolve um link escrito do ponto de vista da home para a página atual."""
    if href.startswith(("#", "?")):
        return href if home else f"{root}index.html{href}"
    return href if href.startswith("http") else f"{root}{href}"


MENU = [("Início", "#inicio"), ("Sobre", "#sobre"), ("Serviços", "#servicos"), ("Reforma", "#reforma"),
        ("Aplicativo", "#aplicativo"), ("Conteúdos", "#conteudos"), ("Contato", "#contato")]

SERVICOS_RODAPE = [
    ("Assessoria ao Produtor Rural", "#assessoria"),
    ("Livro Caixa", "#livro-caixa"),
    ("Nota Fiscal Rural", "conteudos/nota-fiscal-produtor-rural.html"),
    ("Gestão Tributária", "conteudos/planejamento-tributario-agronegocio.html"),
    ("Imposto de Renda", "conteudos/imposto-de-renda-produtor-rural.html"),
    ("Holding Rural", "conteudos/holding-rural-quando-faz-sentido.html"),
    ("Certificado Digital", "?assunto=certificado#contato"),
]


def cabecalho(root="", home=False, atual=""):
    itens = ""
    for nome, href in MENU:
        if not home and nome == "Conteúdos":
            href = "conteudos/index.html"
        marcado = ' class="ativo" aria-current="page"' if nome == atual else ""
        itens += f'<li><a href="{link(href, root, home)}"{marcado}>{nome}</a></li>'
    return f'''<header class="site-header">
  {marca(root, home)}
  <nav class="main-nav" id="menu" aria-label="Principal"><ul>{itens}</ul></nav>
  <div class="header-side">
    {botao("Iniciar atendimento", link("#contato", root, home), "btn-light header-cta")}
    <button class="nav-toggle" aria-expanded="false" aria-controls="menu" aria-label="Abrir menu">{ic("menu")}</button>
  </div>
</header>'''


def rodape(root="", home=False):
    def l(href):
        return link(href, root, home)

    servicos = "".join(f'<li><a href="{l(href)}">{nome}</a></li>' for nome, href in SERVICOS_RODAPE)
    return f'''<footer class="site-footer">
  {marca_dagua("wm-footer")}
  <div class="footer-top">
    {marca(root, home)}
    <p>Você cuida da produção.<br>A E&amp;E ajuda a cuidar do resto.</p>
    {botao("Iniciar atendimento", l("#contato"), "btn-light")}
  </div>
  <div class="footer-cols">
    <div><h2>E&amp;E</h2><ul><li><a href="{l("#sobre")}">Quem somos</a></li><li><a href="{l("#equipe")}">Equipe</a></li><li><a href="{l("#aplicativo")}">Aplicativo</a></li><li><a href="{l("conteudos/index.html")}">Conteúdos</a></li></ul></div>
    <div><h2>Serviços</h2><ul>{servicos}</ul></div>
    <div><h2>Informação</h2><ul><li><a href="{l("#reforma")}">Reforma Tributária</a></li><li><a href="{l("indique-e-ganhe.html")}">Indique e Ganhe</a></li><li><a href="{l("privacidade.html")}">Política de Privacidade</a></li><li><a href="{l("termos.html")}">Termos de Uso</a></li></ul></div>
    <div><h2>Escritórios</h2><ul><li>Bom Repouso - MG</li><li>Bueno Brandão - MG</li></ul></div>
  </div>
  <div class="footer-bottom">
    <span>© <span id="ano">2026</span> E&amp;E Contabilidade. Todos os direitos reservados.</span>
    <a class="to-top" href="#inicio">Voltar ao topo <span class="round" aria-hidden="true">↑</span></a>
  </div>
</footer>'''


def documento(titulo_pagina, descricao, corpo, caminho, root="", home=False, atual="", classe="", ld=(),
              scripts="", indexar=True, tipo="website", imagem=IMAGEM_PADRAO):
    """`caminho` é o arquivo gerado (ex.: "conteudos/index.html"); `ld` é uma lista de dicionários schema.org."""
    dados = "".join(ld_json(d) for d in ld)
    if indexar:
        seo = (f'<link rel="canonical" href="{url(caminho)}">\n'
               f'<meta property="og:url" content="{url(caminho)}">')
    else:
        seo = '<meta name="robots" content="noindex, follow">'
    flutuante = (f'<a class="wa-float" data-wa {_contato("whatsapp")} aria-label="Falar pelo WhatsApp">{WA}</a>')
    pagina = f'''<!doctype html>
<html lang="pt-BR" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo_pagina)}</title>
<meta name="description" content="{esc(descricao)}">
{seo}
<meta property="og:site_name" content="{esc(NOME_SITE)}">
<meta property="og:type" content="{tipo}">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{esc(titulo_pagina)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:image" content="{DOMINIO}/{imagem}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#10231d">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Baskervville&family=Red+Hat+Display:wght@500;600;700&family=Red+Hat+Text:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/css/style.css">
{dados}
</head>
<body class="{classe}">
<a class="skip-link" href="#conteudo-principal">Ir para o conteúdo</a>
{SPRITE}
{cabecalho(root, home, atual)}

<main id="conteudo-principal">
{corpo}
</main>

{rodape(root, home)}
{flutuante}
<script src="{root}assets/vendor/gsap.min.js"></script>
<script src="{root}assets/js/site.js"></script>
<script src="{root}assets/js/motion.js"></script>
{scripts}
<script>document.getElementById("ano").textContent = new Date().getFullYear();</script>
</body>
</html>
'''
    # Links internos apontam para a pasta ("./", "conteudos/"), nunca para index.html (URL duplicada).
    return re.sub(r'href="(/?(?:[\w.-]+/)*)index\.html([?#][^"]*)?"',
                  lambda m: f'href="{m[1] or "./"}{m[2] or ""}"', pagina)
