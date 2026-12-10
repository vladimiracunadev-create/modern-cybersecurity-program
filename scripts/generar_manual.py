# -*- coding: utf-8 -*-
"""
Genera el MANUAL del curso en PDF: consolida las 385 clases y los recursos
transversales en un unico documento ordenado.

  - manual/MANUAL.pdf  render imprimible (via Microsoft Edge/Chrome headless)

El Markdown consolidado se construye en memoria como paso intermedio (se
convierte a HTML y de ahi a PDF); no se deja ningun .md en el repositorio.

El manual respeta el orden global 001->385 agrupado en las 23 partes, con
portada, aviso etico e indice enlazado a cada clase.

Transformaciones sobre cada README de clase para que funcione como documento
lineal (y no como pagina suelta):
  - Los encabezados bajan un nivel: la parte es H1, la clase H2, sus secciones
    H3+ (respetando los bloques de codigo, donde '#' no es encabezado).
  - Se quitan las secciones que solo tienen sentido navegando el repo:
    "Material descargable", "Clase anterior" y "Siguiente clase".
  - Los enlaces a otras clases pasan a anclas internas (#clase-NNN); el resto de
    enlaces/imagenes relativos pasan a URL absoluta de GitHub (blob/raw), para
    que no queden rotos fuera de su carpeta.

Uso:
    python scripts/generar_manual.py                 # genera manual/MANUAL.pdf
    python scripts/generar_manual.py --volcar-md R   # ademas escribe el MD en R (debug)
"""
from __future__ import annotations

import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import unescape as html_unescape

import markdown

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mermaid_svg import dibujar as dibujar_diagramas  # noqa: E402
from salida_atomica import publicar  # noqa: E402
from graficos_svg import como_bloques  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES = os.path.join(ROOT, "classes")
OUT_DIR = os.path.join(ROOT, "manual")
RECURSO_CRUZAR_LINEA = os.path.join(ROOT, "docs", "cruzar-la-linea-consecuencias-reales.md")
RECURSO_CAAS = os.path.join(ROOT, "docs", "cybercrime-as-a-service.md")
RECURSO_GAME_SECURITY = os.path.join(ROOT, "docs", "modelo-operativo-game-security.md")

REPO = "vladimiracunadev-create/modern-cybersecurity-program"
BLOB = f"https://github.com/{REPO}/blob/main/"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"

# Secciones que se eliminan del README al consolidar (no aplican a un manual lineal).
CUT_MARKERS = ("📥 Material descargable", "⬅️ Clase anterior", "➡️ Siguiente clase")

NAVEGADORES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

CSS = """
@page { size: A4; margin: 16mm 15mm; }
* { box-sizing: border-box; }
body { font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
       font-size: 10.5pt; line-height: 1.45; color: #1a1f24; margin: 0; }
h1 { font-size: 21pt; color: #0b3d2e; border-bottom: 3px solid #2e8b57;
     padding-bottom: 5px; margin: 26px 0 12px; page-break-before: always; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 15pt; color: #0b3d2e; border-bottom: 1px solid #cdd8d1;
     padding-bottom: 3px; margin: 22px 0 8px; page-break-after: avoid; }
h3 { font-size: 12pt; color: #24503f; margin: 14px 0 6px; page-break-after: avoid; }
h4 { font-size: 11pt; color: #24503f; margin: 12px 0 4px; }
p, li { orphans: 2; widows: 2; }
code { font-family: "Cascadia Code", Consolas, monospace; font-size: 9pt;
       background: #f2f5f3; padding: 1px 4px; border-radius: 3px; }
pre { background: #f6f8f7; border: 1px solid #dde5e0; border-radius: 5px;
      padding: 9px 11px; overflow-x: auto; page-break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 8.6pt; line-height: 1.4; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9pt;
        page-break-inside: avoid; }
th, td { border: 1px solid #c4ccd2; padding: 4px 7px; text-align: left;
         vertical-align: top; }
th { background: #eaf3ee; }
blockquote { border-left: 3px solid #2e8b57; margin: 8px 0; padding: 3px 12px;
             background: #f5f9f7; color: #333; page-break-inside: avoid; }
a { color: #0b6; text-decoration: none; }
img { max-width: 100%; }
div.mermaid { background: transparent; border: 0; text-align: center;
              page-break-inside: avoid; }
div.mermaid svg { display: block; max-width: 100%; max-height: 245mm;
                  width: auto; height: auto; margin: 0 auto; }
hr { border: 0; border-top: 1px solid #d5ddd8; margin: 18px 0; }
.portada { page-break-after: always; text-align: center; padding-top: 60mm; }
.portada h1 { border: 0; page-break-before: avoid; font-size: 30pt; }
.portada .sub { font-size: 13pt; color: #24503f; margin-top: 8px; }
.portada .meta { font-size: 11pt; color: #556; margin-top: 26px; }
.toc a { color: #1a1f24; }
.toc-parte { font-weight: 600; margin-top: 10px; color: #0b3d2e; }
"""


def encontrar_navegador() -> str | None:
    for ruta in NAVEGADORES:
        if os.path.isfile(ruta):
            return ruta
    return shutil.which("msedge") or shutil.which("chrome")


def clases_ordenadas():
    """[(num, parte_dir, parte_titulo, clase_dir_rel, ruta_readme)] en orden global."""
    out = []
    for parte in sorted(os.listdir(CLASSES)):
        pdir = os.path.join(CLASSES, parte)
        if not (os.path.isdir(pdir) and parte.startswith("parte-")):
            continue
        for clase in sorted(os.listdir(pdir)):
            cdir = os.path.join(pdir, clase)
            readme = os.path.join(cdir, "README.md")
            m = re.match(r"^(\d{3})-", clase)
            if m and os.path.isfile(readme):
                rel = os.path.relpath(cdir, ROOT).replace("\\", "/")
                out.append((int(m.group(1)), parte, rel, readme))
    out.sort(key=lambda t: t[0])
    return out


def titulo_parte(parte_dir: str) -> str:
    """Lee el H1 (o la primera linea **negrita**) del README de la parte."""
    readme = os.path.join(CLASSES, parte_dir, "README.md")
    if os.path.isfile(readme):
        with open(readme, encoding="utf-8") as f:
            for linea in f:
                if linea.startswith("# "):
                    return linea[2:].strip()
    # fallback: del slug "parte-3-hacking-..." -> "Parte 3 — Hacking ..."
    m = re.match(r"parte-(\d+)-(.+)", parte_dir)
    if m:
        return f"Parte {m.group(1)} — {m.group(2).replace('-', ' ').capitalize()}"
    return parte_dir


def h1_de(readme: str) -> str:
    with open(readme, encoding="utf-8") as f:
        for linea in f:
            if linea.startswith("# "):
                return linea[2:].strip()
    return ""


def cortar_secciones_finales(md: str) -> str:
    """Trunca desde la primera seccion H2 de navegacion/material (van al final)."""
    lineas = md.split("\n")
    corte = len(lineas)
    for i, linea in enumerate(lineas):
        if re.match(r"^##\s", linea) and any(mk in linea for mk in CUT_MARKERS):
            corte = min(corte, i)
    return "\n".join(lineas[:corte]).rstrip() + "\n"


def subir_headings(md: str, inc: int = 1, maxlvl: int = 6) -> str:
    """Aumenta el nivel de los encabezados, sin tocar los '#' dentro de code fences."""
    out, en_fence = [], False
    for linea in md.split("\n"):
        if re.match(r"^\s*(```|~~~)", linea):
            en_fence = not en_fence
            out.append(linea)
            continue
        if not en_fence:
            m = re.match(r"^(#{1,6})(\s)", linea)
            if m:
                nivel = min(len(m.group(1)) + inc, maxlvl)
                linea = "#" * nivel + linea[len(m.group(1)):]
        out.append(linea)
    return "\n".join(out)


LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(\s+\"[^\"]*\")?\)")
CLASE_RE = re.compile(r"(?:^|/)(\d{3})-[^/]+/README\.md$")


def reescribir_enlaces(md: str, clase_dir_rel: str) -> str:
    """Enlaces a otras clases -> #clase-NNN; el resto de relativos -> URL absoluta."""

    def repl(m):
        img, texto, href, titulo = m.groups()
        titulo = titulo or ""
        if href.startswith(("http://", "https://", "#", "mailto:")):
            destino = href
        else:
            mc = CLASE_RE.search(href.split("#")[0])
            if mc and not img:
                destino = f"#clase-{mc.group(1)}"
            else:
                # resuelve el relativo respecto a la carpeta de la clase
                objetivo = os.path.normpath(
                    os.path.join(clase_dir_rel, href)
                ).replace("\\", "/")
                base = RAW if img else BLOB
                destino = base + objetivo
        return f"{img}[{texto}]({destino}{titulo})"

    return LINK_RE.sub(repl, md)


def procesar_clase(num: int, clase_dir_rel: str, readme: str) -> str:
    with open(readme, encoding="utf-8") as f:
        md = como_bloques(f.read())
    md = cortar_secciones_finales(md)
    md = reescribir_enlaces(md, clase_dir_rel)
    md = subir_headings(md, inc=1)
    ancla = f'<a id="clase-{num:03d}"></a>\n\n'
    return ancla + md.rstrip() + "\n"


def procesar_recurso_cruzar_linea() -> str:
    """Convierte el recurso transversal en un capítulo autónomo del manual."""
    with open(RECURSO_CRUZAR_LINEA, encoding="utf-8") as f:
        md = como_bloques(f.read())
    md = reescribir_enlaces(md, "docs")
    return '<a id="recurso-cruzar-linea"></a>\n\n' + md.rstrip() + "\n"


def procesar_recurso_caas() -> str:
    """Convierte el recurso CaaS en un capítulo autónomo del manual."""
    with open(RECURSO_CAAS, encoding="utf-8") as f:
        md = como_bloques(f.read())
    md = reescribir_enlaces(md, "docs")
    return '<a id="recurso-caas"></a>\n\n' + md.rstrip() + "\n"


def procesar_recurso_game_security() -> str:
    """Convierte el modelo operativo de Game Security en capítulo del manual."""
    with open(RECURSO_GAME_SECURITY, encoding="utf-8") as f:
        md = como_bloques(f.read())
    md = reescribir_enlaces(md, "docs")
    return '<a id="recurso-game-security"></a>\n\n' + md.rstrip() + "\n"


def construir_md(clases) -> str:
    n_clases = len(clases)
    partes_orden = []
    for _, parte, _, _ in clases:
        if parte not in partes_orden:
            partes_orden.append(parte)
    n_partes = len(partes_orden)

    p = []
    # Portada (HTML puro: el markdown dentro de un <div> no se procesaria)
    p.append(
        '<div class="portada">\n'
        "<h1>🛡️ Programa de Ciberseguridad Moderna</h1>\n"
        '<p class="sub">Manual completo · de fundamentos a nivel experto</p>\n'
        f'<p class="meta">{n_clases} clases · {n_partes} partes · '
        "3 recursos transversales · generado automáticamente desde el repositorio</p>\n"
        "</div>\n"
    )

    # Aviso etico (un solo blockquote continuo: la linea ">" evita MD028)
    p.append(
        "\n> ⚠️ **Uso ético y legal.** Todo el contenido ofensivo de este programa "
        "(explotación, malware, Red Team, cracking) es para **aprendizaje "
        "autorizado, laboratorios propios, CTFs y trabajo profesional con permiso "
        "explícito**. Atacar sistemas sin autorización es delito en prácticamente "
        "todos los países.\n"
        ">\n"
        f"> 📖 Este manual consolida las {n_clases} clases y los recursos transversales "
        "**¿Y si cruzas la línea?**, **Cybercrime-as-a-Service** y el "
        "**Modelo operativo de Game Security**. La versión "
        "navegable, los laboratorios y los recursos interactivos están en el "
        f"[repositorio]({BLOB.rstrip('/')}) y en el "
        f"[sitio del curso](https://{REPO.split('/')[0]}.github.io/{REPO.split('/')[1]}/).\n"
    )

    # Indice
    p.append("\n---\n\n# 📑 Índice\n")
    p.append("\n- [⚠️ Recurso transversal: ¿Y si cruzas la línea?](#recurso-cruzar-linea)\n")
    p.append("- [🕸️ Recurso transversal: Cybercrime-as-a-Service](#recurso-caas)\n")
    p.append("- [🎮 Recurso transversal: Modelo operativo de Game Security](#recurso-game-security)\n")
    parte_actual = None
    for num, parte, _, readme in clases:
        if parte != parte_actual:
            parte_actual = parte
            p.append(f'\n<p class="toc-parte">{titulo_parte(parte)}</p>\n\n')
        titulo = h1_de(readme)
        p.append(f"- [{titulo}](#clase-{num:03d})\n")

    # Recurso transversal: aparece antes de las partes porque fija el marco de
    # autorización y consecuencias para todo el contenido de doble uso.
    p.append("\n---\n\n" + procesar_recurso_cruzar_linea() + "\n")
    p.append("\n---\n\n" + procesar_recurso_caas() + "\n")
    p.append("\n---\n\n" + procesar_recurso_game_security() + "\n")

    # Contenido de las clases
    parte_actual = None
    for num, parte, clase_dir_rel, readme in clases:
        if parte != parte_actual:
            parte_actual = parte
            p.append(f"\n---\n\n# {titulo_parte(parte)}\n")
        p.append("\n" + procesar_clase(num, clase_dir_rel, readme) + "\n")

    return "".join(p).rstrip() + "\n"


# Bloques ```mermaid: el fenced_code de python-markdown los deja como
# <pre><code class="language-mermaid"> con el contenido escapado.
MERMAID_HTML_RE = re.compile(
    r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL
)


def incrustar_diagramas(html_text: str) -> tuple[str, int, int]:
    """Cambia cada bloque mermaid por su SVG ya dibujado.

    Antes esta pagina cargaba mermaid.js y confiaba en que Chrome esperase a que
    dibujara los cientos de diagramas antes de imprimir. No lo hacia: el PDF salia sin
    ninguno, y subir el presupuesto de tiempo virtual de 60 s a 900 s no cambiaba
    nada (mismo tamano de fichero, mismos cero diagramas). Ahora los SVG llegan
    dibujados desde la cache y la pagina que se imprime no ejecuta JavaScript.
    """
    fuentes = [html_unescape(m) for m in MERMAID_HTML_RE.findall(html_text)]
    if not fuentes:
        return html_text, 0, 0
    svgs = dibujar_diagramas(fuentes)

    faltan = 0

    def reemplazo(match: "re.Match[str]") -> str:
        nonlocal faltan
        fuente = html_unescape(match.group(1)).strip()
        svg = svgs.get(fuente)
        if not svg:
            faltan += 1
            # Sin SVG se deja el bloque tal cual: es feo, pero es honesto y el
            # recuento de abajo lo dice en voz alta.
            return match.group(0)
        return f'<div class="mermaid">{svg}</div>'

    return MERMAID_HTML_RE.sub(reemplazo, html_text), len(fuentes), faltan


def md_a_html(md_text: str) -> str:
    cuerpo = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list", "toc", "md_in_html"],
    )
    cuerpo, total, faltan = incrustar_diagramas(cuerpo)
    if total:
        print(f"Diagramas incrustados: {total - faltan}/{total}.")
    if faltan:
        print(f"AVISO: {faltan} diagrama(s) sin dibujar; revisa su sintaxis mermaid.")
    return (
        "<!doctype html><html lang='es'><head><meta charset='utf-8'>"
        f"<style>{CSS}</style></head><body>{cuerpo}</body></html>"
    )


TIMEOUT_S = 1200

# Un manual de 385 clases no baja de varios megas; por debajo de esto la
# impresion salio mal aunque el navegador diga que termino bien.
MIN_PDF_BYTES = 5_000_000


def generar_pdf(nav: str, html_path: str, pdf_path: str) -> None:
    """Imprime la pagina y comprueba que el PDF salio, antes de publicarlo.

    Se imprime a un temporal: el navegador escribe con stderr silenciado, y si no
    puede sobrescribir el manual anterior (en Windows pasa mientras el antivirus
    lo tiene mapeado) el fallo era invisible y quedaba el PDF viejo en su sitio,
    con fecha vieja, como si se hubiera regenerado.

    Ya no hay JavaScript que esperar —los diagramas llegan dibujados—, asi que
    tampoco hace falta presupuesto de tiempo virtual (que ademas nunca sirvio
    para esto: se agotaba mucho antes de que mermaid terminara).
    """
    tmp_pdf = pdf_path + ".tmp"
    if os.path.exists(tmp_pdf):
        os.remove(tmp_pdf)
    uri = "file:///" + html_path.replace("\\", "/")
    playwright_node = os.environ.get("PLAYWRIGHT_NODE")
    if playwright_node:
        helper = os.path.join(os.path.dirname(__file__), "imprimir_pdf_playwright.js")
        subprocess.run([playwright_node, helper, html_path, tmp_pdf], check=True, timeout=TIMEOUT_S)
    else:
        # Perfil propio y desechable: sin él, si ya hay un Edge abierto el comando se delega en esa
        # instancia, termina con código 0 y no escribe ningún PDF.
        with tempfile.TemporaryDirectory(prefix="manual-edge-") as perfil:
            subprocess.run(
                [nav, "--headless=new", "--disable-gpu", "--no-first-run",
                 "--no-default-browser-check", "--no-pdf-header-footer",
                 f"--user-data-dir={perfil}",
                 f"--print-to-pdf={tmp_pdf}", uri],
                check=True, timeout=TIMEOUT_S,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
    publicar(tmp_pdf, pdf_path, MIN_PDF_BYTES)


# Etiqueta de nodo mermaid: A["Texto"], B(Texto), C{Texto}. Sirve de sonda para
# comprobar, ya sobre el PDF, que el diagrama de esa clase acabo dibujado.
ETIQUETA_MERMAID = re.compile(
    r'[\[\(\{]{1,2}"?([A-Za-zÁÉÍÓÚÑáéíóúñ][^"\]\)\}\|<>\n]{5,28})"?[\]\)\}]{1,2}'
)
BLOQUE_MERMAID = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)


def sondas_de_diagramas(clases, cada: int = 15) -> list[tuple[int, str]]:
    """Una etiqueta por clase muestreada que SOLO exista dentro de su diagrama.

    Si la etiqueta tambien aparece en la prosa, encontrarla en el PDF no probaria
    nada; por eso se descartan las que el texto de la clase ya menciona.
    """
    sondas: list[tuple[int, str]] = []
    for num, _parte, _dir_rel, readme in clases[::cada]:
        md = como_bloques(open(readme, encoding="utf-8").read())
        bloques = BLOQUE_MERMAID.findall(md)
        if not bloques:
            continue
        prosa = BLOQUE_MERMAID.sub("", md)
        for etiqueta in ETIQUETA_MERMAID.findall(bloques[0]):
            etiqueta = etiqueta.strip()
            if etiqueta and etiqueta not in prosa:
                sondas.append((num, etiqueta))
                break
    return sondas


def verificar_diagramas(pdf_path: str, clases) -> bool:
    """Abre el PDF y comprueba que los diagramas muestreados estan dentro.

    Un PDF de 1.200 paginas con el peso esperado puede seguir teniendo decenas de
    diagramas sin dibujar; el tamano del fichero no lo delata. Se necesita pypdf;
    si no esta, se avisa y no se bloquea.
    """
    try:
        from pypdf import PdfReader
    except ImportError:
        print("AVISO: sin pypdf no se puede verificar el PDF (pip install pypdf).")
        return True

    sondas = sondas_de_diagramas(clases)
    if not sondas:
        print("AVISO: no se encontraron etiquetas de diagrama que muestrear.")
        return True

    texto = "\n".join((pagina.extract_text() or "") for pagina in PdfReader(pdf_path).pages)

    def esta(etiqueta: str) -> bool:
        # Mermaid parte las etiquetas largas en varias lineas dentro del nodo, y
        # al extraer el texto del PDF llegan separadas: se compara tolerando el
        # espaciado para no dar por ausente un diagrama que si esta dibujado.
        if etiqueta in texto:
            return True
        return re.search(r"\s*".join(re.escape(p) for p in etiqueta.split()), texto) is not None

    faltan = [(num, etq) for num, etq in sondas if not esta(etq)]
    print(f"Diagramas verificados: {len(sondas) - len(faltan)}/{len(sondas)} sondas encontradas.")
    if faltan:
        print(f"FALLA: {len(faltan)} diagrama(s) no llegaron al PDF: {faltan[:5]}")
        print("       Revisa los diagramas de diagramas/ y su sintaxis mermaid.")
        return False
    return True


def verificar_recurso(pdf_path: str) -> bool:
    """Comprueba que los recursos transversales llegaron completos al PDF."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return True
    texto = "\n".join((pagina.extract_text() or "") for pagina in PdfReader(pdf_path).pages)
    marcadores = (
        "¿Y si cruzas la línea?",
        "El espejo de las capacidades profesionales",
        "Línea temporal común",
        "Autoridad investigadora",
        "No solo puedes perder la libertad",
        "Cybercrime-as-a-Service",
        "Stresser, booter y prueba de carga autorizada",
        "observación ≠ indicador ≠ inferencia ≠ atribución",
        "acciones contra servicios DDoS-for-hire en 2025",
        "Modelo operativo y responsabilidades por rol",
        "Modelo operativo de Game Security",
        "Dos perfiles centrales, no un cargo universal",
        "Límites de seguridad de la práctica",
    )
    def esta(marcador: str) -> bool:
        return re.search(r"\s*".join(re.escape(p) for p in marcador.split()), texto) is not None

    faltan = [m for m in marcadores if not esta(m)]
    if faltan:
        print(f"FALLA: el recurso transversal quedó incompleto en el PDF: {faltan}")
        return False
    print(f"Recurso transversal verificado: {len(marcadores)}/{len(marcadores)} marcadores.")
    return True


def main() -> int:
    clases = clases_ordenadas()
    if not clases:
        print("ERROR: no se encontraron clases")
        return 1

    # El Markdown consolidado es solo un intermedio (MD -> HTML -> PDF): se
    # mantiene en memoria y no se escribe ningun .md en el repositorio.
    md_text = construir_md(clases)
    kb = len(md_text.encode("utf-8")) / 1024
    print(f"Manual consolidado: {len(clases)} clases, {kb:.0f} KB de Markdown (intermedio).")

    if "--volcar-md" in sys.argv:  # solo para depurar el contenido
        destino = sys.argv[sys.argv.index("--volcar-md") + 1]
        with open(destino, "w", encoding="utf-8", newline="\n") as f:
            f.write(md_text)
        print(f"Markdown volcado en: {destino}")

    nav = encontrar_navegador()
    if not nav:
        print("ERROR: no se encontró Edge/Chrome; no se puede generar el PDF.")
        return 1

    os.makedirs(OUT_DIR, exist_ok=True)
    html = md_a_html(md_text)
    pdf_path = os.path.join(OUT_DIR, "MANUAL.pdf")
    with tempfile.NamedTemporaryFile(
        "w", suffix=".html", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(html)
        html_path = tmp.name
    try:
        generar_pdf(nav, html_path, pdf_path)
    finally:
        os.unlink(html_path)

    mb = os.path.getsize(pdf_path) / 1024 / 1024
    print(f"MANUAL.pdf generado: {mb:.1f} MB  ({nav.split(chr(92))[-1]}).")

    if not verificar_diagramas(pdf_path, clases):
        return 1
    if not verificar_recurso(pdf_path):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
