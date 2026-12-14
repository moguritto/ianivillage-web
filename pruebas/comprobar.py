#!/usr/bin/env python3
"""Pruebas básicas de la web estática de docs/. Solo usa la biblioteca estándar.

Uso:  python3 pruebas/comprobar.py

Comprueba en cada página HTML:
  - que el HTML está bien anidado (etiquetas abiertas y cerradas en orden),
  - que lleva lang="es", <title> y un único <h1> (salvo las redirecciones),
  - que los enlaces e imágenes internos existen y que las anclas (#algo) apuntan a un id real,
  - que las imágenes tienen alt, width y height,
  - que los enlaces con target="_blank" llevan rel="noopener",
  - que el JSON-LD es JSON válido,
  - que no quedan console.log olvidados.
Y además: url() del CSS, sitemap.xml bien formado y robots.txt.
Devuelve código 1 si encuentra algún problema.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

DOCS = Path(__file__).resolve().parent.parent / "docs"
VACIAS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
          "source", "track", "wbr"}
# Etiquetas cuyo cierre es opcional en HTML.
CIERRE_OPCIONAL = {"p", "li", "dt", "dd", "option", "tr", "td", "th", "thead", "tbody"}


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pila, self.errores = [], []
        self.ids, self.enlaces, self.imgs = set(), [], []
        self.lang = None
        self.h1 = 0
        self.titulo = False
        self.jsonld, self._en_jsonld, self._en_script = [], False, False
        self.scripts = []
        self.redireccion = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            if a["id"] in self.ids:
                self.errores.append(f'id repetido: "{a["id"]}"')
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "title":
            self.titulo = True
        elif tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
            self.redireccion = True
        elif tag == "a":
            self.enlaces.append(("href", a.get("href"), a))
        elif tag == "link":
            self.enlaces.append(("href", a.get("href"), a))
        elif tag == "img":
            self.imgs.append(a)
            self.enlaces.append(("src", a.get("src"), a))
        elif tag == "script":
            self._en_script = True
            if a.get("src"):
                self.enlaces.append(("src", a["src"], a))
            self._en_jsonld = a.get("type") == "application/ld+json"
        if tag not in VACIAS:
            self.pila.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VACIAS and self.pila and self.pila[-1][0] == tag:
            self.pila.pop()

    def handle_endtag(self, tag):
        if tag in VACIAS:
            return
        if tag == "script":
            self._en_script = self._en_jsonld = False
        while self.pila and self.pila[-1][0] != tag and self.pila[-1][0] in CIERRE_OPCIONAL:
            self.pila.pop()
        if self.pila and self.pila[-1][0] == tag:
            self.pila.pop()
        else:
            self.errores.append(f"línea {self.getpos()[0]}: </{tag}> sin abrir o mal anidado")

    def handle_data(self, data):
        if self._en_jsonld:
            self.jsonld.append(data)
        elif self._en_script:
            self.scripts.append(data)


def destino(origen: Path, url: str):
    """Devuelve (archivo, ancla) para un enlace interno, o None si es externo."""
    partes = urlsplit(url)
    if partes.scheme or partes.netloc:
        return None
    ruta = unquote(partes.path)
    if not ruta:
        archivo = origen
    elif ruta.startswith("/"):
        archivo = DOCS / ruta.lstrip("/")
    else:
        archivo = (origen.parent / ruta).resolve()
    if archivo.is_dir() or ruta.endswith("/"):
        archivo = archivo / "index.html"
    return archivo, partes.fragment


def main():
    problemas = []
    paginas = {}
    for f in sorted(DOCS.rglob("*.html")):
        p = Pagina()
        p.feed(f.read_text(encoding="utf-8"))
        p.close()
        paginas[f.resolve()] = p

    for f, p in paginas.items():
        rel = f.relative_to(DOCS)
        mal = lambda m: problemas.append(f"{rel}: {m}")
        for e in p.errores:
            mal(e)
        for tag, linea in p.pila:
            if tag not in CIERRE_OPCIONAL | {"html", "head", "body"}:
                mal(f"<{tag}> de la línea {linea} sin cerrar")
        if p.lang != "es":
            mal(f'lang="{p.lang}" (se espera "es")')
        if not p.titulo:
            mal("sin <title>")
        if not p.redireccion and p.h1 != 1:
            mal(f"tiene {p.h1} <h1> (se espera uno)")
        for bloque in p.jsonld:
            try:
                json.loads(bloque)
            except ValueError as e:
                mal(f"JSON-LD no válido: {e}")
        if any("console.log" in s for s in p.scripts):
            mal("console.log olvidado")
        for img in p.imgs:
            for atr in ("alt", "width", "height"):
                if atr not in img:
                    mal(f'imagen {img.get("src")} sin {atr}')
        for _, url, a in p.enlaces:
            if a.get("target") == "_blank" and "noopener" not in a.get("rel", ""):
                mal(f'{url} con target="_blank" sin rel="noopener"')
            if not url or url.startswith(("mailto:", "tel:", "data:", "javascript:")):
                continue
            d = destino(f, url)
            if d is None:
                continue
            archivo, ancla = d
            if not archivo.exists():
                mal(f"enlace roto: {url}")
            elif ancla and archivo.suffix == ".html":
                otra = paginas.get(archivo.resolve())
                if otra is not None and ancla not in otra.ids:
                    mal(f"ancla inexistente: {url}")

    for css in DOCS.rglob("*.css"):
        texto = css.read_text(encoding="utf-8")
        for url in re.findall(r"url\(\s*['\"]?([^'\")]+)", texto):
            if url.startswith("data:"):
                continue
            if not (css.parent / url).exists():
                problemas.append(f"{css.relative_to(DOCS)}: url() rota: {url}")

    for js in DOCS.rglob("*.js"):
        if "console.log" in js.read_text(encoding="utf-8"):
            problemas.append(f"{js.relative_to(DOCS)}: console.log olvidado")

    try:
        ET.parse(DOCS / "sitemap.xml")
    except (ET.ParseError, FileNotFoundError) as e:
        problemas.append(f"sitemap.xml: {e}")
    robots = DOCS / "robots.txt"
    if not robots.exists() or "Sitemap:" not in robots.read_text(encoding="utf-8"):
        problemas.append("robots.txt: falta o no indica el sitemap")

    if problemas:
        print(f"{len(problemas)} problema(s):")
        for m in problemas:
            print("  -", m)
        return 1
    print(f"Todo bien: {len(paginas)} páginas HTML revisadas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
