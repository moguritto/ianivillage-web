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
  - que no quedan console.log olvidados,
  - si la página lleva CSP en <meta>, que cada script en línea está autorizado por su hash.
  - que el texto visible está de verdad en castellano (coherente con lang="es").
SEO de las páginas indexables (sin noindex): <title> y descripción únicos, canonical,
Open Graph completo con og:url igual al canonical, y sitemap.xml con exactamente esas URL.
Y además: url() del CSS, robots.txt apuntando al sitemap y contraste AA de los
pares de colores de marca definidos en :root de estilo.css.
Devuelve código 1 si encuentra algún problema.
"""
import base64
import hashlib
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
BLOQUES = {"p", "li", "h1", "h2", "h3", "h4", "td", "th", "blockquote", "figcaption"}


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
        self.noindex = False
        self.meta = {}
        self.canonical = None
        self.texto = []
        self._oculto = 0
        self.csp = None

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
        elif tag == "meta" and a.get("http-equiv", "").lower() == "content-security-policy":
            self.csp = a.get("content", "")
        elif tag == "meta":
            clave = a.get("name") or a.get("property")
            if clave:
                self.meta[clave] = a.get("content", "")
                if clave == "robots" and "noindex" in a.get("content", ""):
                    self.noindex = True
        elif tag == "a":
            self.enlaces.append(("href", a.get("href"), a))
        elif tag == "link":
            self.enlaces.append(("href", a.get("href"), a))
            if a.get("rel") == "canonical":
                self.canonical = a.get("href")
        elif tag == "img":
            self.imgs.append(a)
            self.enlaces.append(("src", a.get("src"), a))
        elif tag == "script":
            self._en_script = True
            if a.get("src"):
                self.enlaces.append(("src", a["src"], a))
            self._en_jsonld = a.get("type") == "application/ld+json"
        if tag in ("script", "style", "title"):
            self._oculto += 1
        if tag in BLOQUES:
            self.texto.append("\n¶\n")  # separa párrafos para revisar el idioma de cada uno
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
        if tag in ("script", "style", "title"):
            self._oculto = max(0, self._oculto - 1)
        while self.pila and self.pila[-1][0] != tag and self.pila[-1][0] in CIERRE_OPCIONAL:
            self.pila.pop()
        if self.pila and self.pila[-1][0] == tag:
            self.pila.pop()
        else:
            self.errores.append(f"línea {self.getpos()[0]}: </{tag}> sin abrir o mal anidado")

    def handle_data(self, data):
        if not self._oculto:
            self.texto.append(data)
        if self._en_jsonld:
            self.jsonld.append(data)
        elif self._en_script:
            self.scripts.append(data)


# Palabras muy frecuentes de cada idioma, para saber en qué está escrito el texto.
PALABRAS = {
    "es": {"el", "la", "los", "las", "de", "del", "que", "y", "en", "para", "con", "por", "una", "es", "se", "al", "lo", "su", "sus"},
    "gl": {"o", "os", "as", "da", "do", "das", "dos", "non", "unha", "coa", "polo", "pola", "ao", "nun", "artigo"},
    "en": {"the", "and", "of", "to", "is", "with", "for", "you", "your", "this"},
}


def idioma(texto: str):
    palabras = re.findall(r"[a-záéíóúüñ]+", texto.lower())
    cuenta = {k: sum(p in v for p in palabras) for k, v in PALABRAS.items()}
    return max(cuenta, key=cuenta.get), cuenta


def luminancia(hexa: str):
    hexa = hexa.lstrip("#")
    if len(hexa) == 3:
        hexa = "".join(c * 2 for c in hexa)
    canales = [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    canales = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    return 0.2126 * canales[0] + 0.7152 * canales[1] + 0.0722 * canales[2]


def contraste(a: str, b: str):
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# Pares (texto, fondo, mínimo AA) que usa de verdad estilo.css. Se puede poner un color
# directo (#fff) o el nombre de una variable de :root.
PARES_CONTRASTE = [
    ("fento", "neboa", 4.5),     # texto general
    ("musgo", "neboa", 4.5),     # texto secundario sobre niebla
    ("musgo", "luz", 4.5),       # .duracion
    ("musgo", "dourado", 4.5),   # .momento sobre la tarde dorada
    ("fento", "toxo", 4.5),      # botones
    ("fento", "#f7cb48", 4.5),   # botón al pasar el ratón
    ("#ffffff", "fento", 4.5),   # botón flotante y «Saltar al contenido»
    ("lua", "solpor", 4.5),      # texto sobre el anochecer
    ("brezo", "solpor", 4.5),    # texto secundario sobre el anochecer
    ("brezo", "noite", 4.5),
    ("brezo", "fondo", 4.5),     # pie
    ("lua", "fondo", 4.5),
]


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
        if not p.redireccion:
            lengua, cuenta = idioma(" ".join(p.texto))
            if lengua != "es":
                mal(f"el texto parece estar en «{lengua}», no en castellano ({cuenta})")
            elif cuenta["gl"] * 4 > cuenta["es"] or cuenta["en"] * 4 > cuenta["es"]:
                mal(f"demasiadas palabras en otro idioma ({cuenta})")
            for parrafo in " ".join(p.texto).split("¶"):
                lengua, cuenta = idioma(parrafo)
                if lengua != "es" and cuenta[lengua] >= 3:
                    mal(f"párrafo en «{lengua}»: {' '.join(parrafo.split())[:70]}…")
        if p.csp is not None:
            # Cada script en línea tiene que estar autorizado por su hash en la CSP.
            for s in p.scripts:
                if s.strip():
                    h = base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode()
                    if f"'sha256-{h}'" not in p.csp:
                        mal(f"script en línea sin su hash en la CSP: 'sha256-{h}'")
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

    # SEO de las páginas indexables
    indexables = {f: p for f, p in paginas.items()
                  if not p.noindex and not p.redireccion and f.name != "404.html"}
    vistos = {}
    for f, p in indexables.items():
        rel = f.relative_to(DOCS)
        mal = lambda m: problemas.append(f"{rel}: {m}")
        titulo = p.meta.get("og:title")
        for clave in ("description", "og:title", "og:description", "og:url", "og:image", "og:locale", "twitter:card"):
            if not p.meta.get(clave):
                mal(f"falta <meta> {clave}")
        if not p.canonical:
            mal("falta canonical")
        elif p.meta.get("og:url") and p.meta["og:url"] != p.canonical:
            mal(f"og:url ({p.meta['og:url']}) distinto del canonical ({p.canonical})")
        for clave in ("description", "og:title"):
            valor = p.meta.get(clave)
            if valor:
                if (clave, valor) in vistos:
                    mal(f"{clave} repetido con {vistos[(clave, valor)]}")
                vistos[(clave, valor)] = rel
    try:
        mapa = ET.parse(DOCS / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        en_mapa = {e.text.strip() for e in mapa.findall(".//s:loc", ns)}
        canonicos = {p.canonical for p in indexables.values() if p.canonical}
        for url in sorted(canonicos - en_mapa):
            problemas.append(f"sitemap.xml: falta {url}")
        for url in sorted(en_mapa - canonicos):
            problemas.append(f"sitemap.xml: {url} no es una página indexable con ese canonical")
    except (ET.ParseError, FileNotFoundError) as e:
        problemas.append(f"sitemap.xml: {e}")

    # Contraste de los colores de marca
    hoja = (DOCS / "estilo.css").read_text(encoding="utf-8")
    raiz = re.search(r":root\s*\{(.*?)\}", hoja, re.S).group(1)
    colores = dict(re.findall(r"--([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,6})", raiz))
    for texto, fondo, minimo in PARES_CONTRASTE:
        a, b = (c if c.startswith("#") else colores.get(c) for c in (texto, fondo))
        if not a or not b:
            problemas.append(f"estilo.css: no encuentro el color {texto if not a else fondo}")
            continue
        r = contraste(a, b)
        if r < minimo:
            problemas.append(f"contraste {texto} sobre {fondo}: {r:.2f}:1 (mínimo {minimo}:1)")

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

    robots = DOCS / "robots.txt"
    if not robots.exists() or "Sitemap: https://ianivillage.com/sitemap.xml" not in robots.read_text(encoding="utf-8"):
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
