#!/usr/bin/env python3
"""Confere o SEO técnico do HTML gerado. Rode na raiz, depois do gerador:  python3 ferramentas/testes/seo.test.py"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

RAIZ = Path(__file__).resolve().parents[2]
DOMINIO = "https://eecontabil.com.br"
falhas = []


def confere(ok, msg):
    if not ok:
        falhas.append(msg)


class Pagina(HTMLParser):
    def __init__(self, texto):
        super().__init__()
        self.titulo, self.metas, self.canonicas, self.links, self.niveis, self.ld, self.ids = "", {}, [], [], [], [], set()
        self._dentro = None
        self.feed(texto)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "title":
            self._dentro = "title"
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._dentro = "ld"
            self.ld.append("")
        elif tag == "meta":
            self.metas[a.get("name") or a.get("property")] = a.get("content")
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonicas.append(a["href"])
        elif re.fullmatch(r"h[1-6]", tag):
            self.niveis.append(int(tag[1]))
        for chave in ("href", "src"):
            if a.get(chave) and tag in ("a", "img", "script", "link"):
                self.links.append(a[chave])

    def handle_endtag(self, tag):
        if tag in ("title", "script"):
            self._dentro = None

    def handle_data(self, d):
        if self._dentro == "title":
            self.titulo += d
        elif self._dentro == "ld":
            self.ld[-1] += d


def endereco(arq):
    return f"{DOMINIO}/" + re.sub(r"\.html$", "", re.sub(r"(^|/)index\.html$", r"\1", arq))


arquivos = sorted(p.relative_to(RAIZ).as_posix() for p in [*RAIZ.glob("*.html"), *RAIZ.glob("conteudos/*.html")])
paginas = {a: Pagina((RAIZ / a).read_text(encoding="utf-8")) for a in arquivos}
indexaveis = []
for arq, p in paginas.items():
    confere(p.titulo and p.metas.get("description"), f"{arq}: sem título ou descrição")
    confere(p.niveis.count(1) == 1, f"{arq}: deve ter exatamente um h1")
    anterior = 0
    for n in p.niveis:
        confere(n <= anterior + 1 or anterior == 0, f"{arq}: pula de h{anterior} para h{n}")
        anterior = n
    if "noindex" in (p.metas.get("robots") or ""):
        confere(not p.canonicas, f"{arq}: noindex não deve ter canônica")
    else:
        indexaveis.append(arq)
        confere(p.canonicas == [endereco(arq)], f"{arq}: canônica errada {p.canonicas}")
        confere(p.metas.get("og:url") == endereco(arq), f"{arq}: og:url diferente da canônica")
    for bloco in p.ld:
        try:
            d = json.loads(bloco)
            confere(d.get("@context") == "https://schema.org" and d.get("@type"), f"{arq}: JSON-LD sem tipo")
        except ValueError as e:
            falhas.append(f"{arq}: JSON-LD inválido ({e})")
    for link in p.links:
        u = urlsplit(link)
        if u.scheme or link.startswith("//"):
            continue
        confere(not u.path.endswith("index.html"), f"{arq}: link para index.html ({link})")
        base = RAIZ if u.path.startswith("/") else (RAIZ / arq).parent
        alvo = (base / u.path.lstrip("/")).resolve() if u.path else RAIZ / arq
        if alvo.is_dir():
            alvo /= "index.html"
        confere(alvo.exists(), f"{arq}: link quebrado {link}")
        if u.fragment and alvo.exists() and alvo.suffix == ".html":
            nome = alvo.relative_to(RAIZ).as_posix()
            if nome in paginas:
                confere(u.fragment in paginas[nome].ids, f"{arq}: âncora inexistente {link}")

for rotulo, valores in (("título", [paginas[a].titulo for a in arquivos]),
                        ("descrição", [paginas[a].metas.get("description") for a in arquivos])):
    confere(len(set(valores)) == len(valores), f"há {rotulo} repetido entre páginas")

mapa = re.findall(r"<loc>(.*?)</loc>", (RAIZ / "sitemap.xml").read_text(encoding="utf-8"))
confere(sorted(mapa) == sorted(map(endereco, indexaveis)), f"sitemap difere das páginas indexáveis: {mapa}")
robots = (RAIZ / "robots.txt").read_text(encoding="utf-8")
confere(f"Sitemap: {DOMINIO}/sitemap.xml" in robots and "Disallow" not in robots, "robots.txt inesperado")
confere('content="noindex"' in (RAIZ / "programa-indicacao/index.html").read_text(encoding="utf-8"), "painel sem noindex")
# informações essenciais no HTML, sem depender de JavaScript
home = (RAIZ / "index.html").read_text(encoding="utf-8")
for trecho in ('href="tel:', 'href="mailto:', 'href="https://wa.me/', "Bom Repouso", "Bueno Brandão"):
    confere(trecho in home, f"home sem {trecho} no HTML")

for f in falhas:
    print("FALHA:", f)
print("\n".join(f"{len(paginas[a].titulo):3d} {len(paginas[a].metas['description']):3d} "
                f"{'busca ' if a in indexaveis else 'fora  '} {a}" for a in arquivos))
print("TUDO OK" if not falhas else f"{len(falhas)} FALHA(S)")
sys.exit(bool(falhas))
