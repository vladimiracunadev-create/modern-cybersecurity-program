#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gráficos SVG propios del programa, generados desde especificaciones JSON.

Mermaid reparte el espacio solo: en un diagrama ancho el texto acaba diminuto. Estos
gráficos tienen un ancho fijo de 680 px, el de una columna de lectura, ajustan el texto
a su caja y usan siempre la misma paleta con el mismo significado. En un teléfono el
sitio no los encoge del todo: se desplazan en horizontal dentro de su marco.

    fuente:  assets/graficos/fuentes/<nombre>.json
    salida:  assets/graficos/<nombre>.svg      (se versiona)

Uso:
    python scripts/graficos_svg.py            # genera los SVG
    python scripts/graficos_svg.py --check    # falla si alguno está desfasado (CI)

Un README los enlaza como una imagen normal:  ![descripción](../../../assets/graficos/x.svg)
Los generadores (sitio, PDF, PPTX, manual, app) llaman a `como_bloques()`, que los
introduce en la misma caché que los diagramas Mermaid: no hace falta otro camino.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))

RAIZ = Path(__file__).resolve().parents[1]
GRAFICOS = RAIZ / "assets" / "graficos"
FUENTES = GRAFICOS / "fuentes"

ANCHO = 680
MARGEN = 20
UTIL = ANCHO - 2 * MARGEN
FUENTE = "system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif"
TINTA, TINTA2, LINEA = "#17202a", "#4a5560", "#c9d1d9"

# Un color por significado, igual en todos los gráficos: (fondo, borde/acento).
COLORES = {
    "ataque": ("#fdecea", "#b3261e"),
    "control": ("#e7f4ec", "#1f6f47"),
    "dato": ("#e8f0fb", "#1f5fbf"),
    "aviso": ("#fdf3e0", "#9a6700"),
    "modelo": ("#f1ecfb", "#6b3fa0"),
    "neutro": ("#f4f6f8", "#57606a"),
}


class ErrorGrafico(Exception):
    """Especificación inválida."""


# --------------------------------------------------------------------------
# Texto
# --------------------------------------------------------------------------
def ancho_texto(texto: str, tam: float, negrita: bool = False) -> float:
    """Estimación prudente (no hay motor tipográfico): sobra sitio antes que falte."""
    unidades = 0.0
    for c in texto:
        if c in "ilí.,:;'|!()[] ":
            unidades += 0.32
        elif c in "mwMW@%":
            unidades += 0.92
        elif c.isupper() or c.isdigit():
            unidades += 0.66
        else:
            unidades += 0.54
    return unidades * tam * (1.07 if negrita else 1.0)


def partir(texto: str, ancho: float, tam: float, negrita: bool = False) -> list[str]:
    lineas: list[str] = []
    for parrafo in str(texto).split("\n"):
        actual = ""
        for palabra in parrafo.split():
            candidata = f"{actual} {palabra}".strip()
            if actual and ancho_texto(candidata, tam, negrita) > ancho:
                lineas.append(actual)
                actual = palabra
            else:
                actual = candidata
            while ancho_texto(actual, tam, negrita) > ancho and len(actual) > 1:
                corte = len(actual) - 1
                while corte > 1 and ancho_texto(actual[:corte] + "-", tam, negrita) > ancho:
                    corte -= 1
                lineas.append(actual[:corte] + "-")
                actual = actual[corte:]
        lineas.append(actual)
    return lineas


class Lienzo:
    def __init__(self):
        self.partes: list[str] = []

    def caja(self, x, y, w, h, fondo, borde, radio=10, grosor=1.2):
        self.partes.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" '
                           f'rx="{radio}" fill="{fondo}" stroke="{borde}" stroke-width="{grosor}"/>')

    def linea(self, x1, y1, x2, y2, color=TINTA2, flecha=True):
        marca = ' marker-end="url(#punta)"' if flecha else ""
        self.partes.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
                           f'stroke="{color}" stroke-width="1.8"{marca}/>')

    def circulo(self, x, y, r, color, texto):
        self.partes.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{color}"/>')
        self.texto(x, y + 5, texto, 14, "#ffffff", True, "middle")

    def texto(self, x, y, texto, tam, color=TINTA, negrita=False, ancla="start"):
        peso = ' font-weight="700"' if negrita else ""
        ancla_ = f' text-anchor="{ancla}"' if ancla != "start" else ""
        self.partes.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{tam}" fill="{color}"'
                           f'{peso}{ancla_}>{escape(str(texto))}</text>')

    def parrafo(self, x, y, texto, ancho, tam, color=TINTA, negrita=False, ancla="start") -> float:
        """Escribe con ajuste de línea desde la parte superior y; devuelve la altura usada."""
        alto = tam * 1.34
        lineas = partir(texto, ancho, tam, negrita)
        for i, linea in enumerate(lineas):
            self.texto(x, y + tam + i * alto, linea, tam, color, negrita, ancla)
        return len(lineas) * alto


def _alto(texto, ancho, tam, negrita=False) -> float:
    return len(partir(texto, ancho, tam, negrita)) * tam * 1.34 if texto else 0


def _color(nombre: str) -> tuple[str, str]:
    if nombre not in COLORES:
        raise ErrorGrafico(f"color desconocido: {nombre!r} (use {', '.join(COLORES)})")
    return COLORES[nombre]


def _bloque(l: Lienzo, x, y, w, d: dict, alto: float | None = None, color="neutro",
            sangria=0) -> float:
    """Tarjeta con título, texto e identificador opcionales. Devuelve su altura."""
    fondo, borde = _color(d.get("color", color))
    interior = w - 24 - sangria
    titulo, texto, ident = d.get("titulo", ""), d.get("texto", ""), d.get("id", "")
    necesario = (_alto(titulo, interior, 15, True) + _alto(texto, interior, 13.5)
                 + (_alto(ident, interior, 12, True) + 2 if ident else 0) + 20)
    alto = max(alto or 0, necesario)
    l.caja(x, y, w, alto, fondo, borde)
    tx, ty = x + 12 + sangria, y + 9
    if titulo:
        ty += l.parrafo(tx, ty, titulo, interior, 15, TINTA, True)
    if texto:
        ty += l.parrafo(tx, ty, texto, interior, 13.5, TINTA2)
    if ident:
        l.parrafo(tx, ty + 2, ident, interior, 12, borde, True)
    return alto


def _alto_bloque(w, d, sangria=0) -> float:
    return _bloque(Lienzo(), 0, 0, w, d, sangria=sangria)


# --------------------------------------------------------------------------
# Tipos de gráfico
# --------------------------------------------------------------------------
def flujo(l: Lienzo, spec: dict, y: float) -> float:
    """Pasos numerados en vertical: el orden se lee sin seguir flechas cruzadas."""
    pasos = spec["pasos"]
    for i, paso in enumerate(pasos):
        alto = _bloque(l, MARGEN + 40, y, UTIL - 40, paso, color="dato")
        _, borde = _color(paso.get("color", "dato"))
        l.circulo(MARGEN + 15, y + 22, 14, borde, str(i + 1))
        if i < len(pasos) - 1:
            l.linea(MARGEN + 15, y + 38, MARGEN + 15, y + alto + 20)
        y += alto + 16
    return y


def cadena(l: Lienzo, spec: dict, y: float) -> float:
    """Dos columnas enfrentadas: qué ocurre y qué lo corta."""
    hueco, w = 36, (UTIL - 36) / 2
    for i, (titulo, color) in enumerate(zip(spec["encabezados"], ("ataque", "control"))):
        x = MARGEN + i * (w + hueco)
        l.texto(x + 2, y + 15, titulo, 14, _color(color)[1], True)
    y += 26
    filas = spec["filas"]
    for n, fila in enumerate(filas):
        izq, der = dict(fila["ataque"]), dict(fila["control"])
        izq.setdefault("color", "ataque")
        der.setdefault("color", "control")
        alto = max(_alto_bloque(w, izq), _alto_bloque(w, der))
        _bloque(l, MARGEN, y, w, izq, alto)
        _bloque(l, MARGEN + w + hueco, y, w, der, alto)
        l.linea(MARGEN + w + hueco - 4, y + alto / 2, MARGEN + w + 6, y + alto / 2, _color("control")[1])
        if n < len(filas) - 1:
            l.linea(MARGEN + w / 2, y + alto, MARGEN + w / 2, y + alto + 18, _color("ataque")[1])
        y += alto + 22
    return y


def columnas(l: Lienzo, spec: dict, y: float) -> float:
    """Dos o tres alternativas lado a lado, para comparar."""
    cols = spec["columnas"]
    if not 2 <= len(cols) <= 3:
        raise ErrorGrafico("«columnas» admite 2 o 3 columnas")
    hueco = 12
    w = (UTIL - hueco * (len(cols) - 1)) / len(cols)
    alto_cab = max(_alto(c["titulo"], w - 24, 15, True) for c in cols) + 18
    alto_items = []
    for c in cols:
        alto_items.append(sum(_alto(i, w - 34, 13.5) + 8 for i in c["items"]) + 10)
    alto_cuerpo = max(alto_items)
    for n, c in enumerate(cols):
        x = MARGEN + n * (w + hueco)
        fondo, borde = _color(c.get("color", "neutro"))
        l.caja(x, y, w, alto_cab + alto_cuerpo, "#ffffff", borde)
        l.caja(x, y, w, alto_cab, fondo, borde)
        l.parrafo(x + 12, y + 8, c["titulo"], w - 24, 15, TINTA, True)
        iy = y + alto_cab + 8
        for item in c["items"]:
            l.texto(x + 11, iy + 13.5, "•", 13.5, borde, True)
            iy += l.parrafo(x + 22, iy, item, w - 34, 13.5, TINTA2) + 8
    return y + alto_cab + alto_cuerpo + 8


def capas(l: Lienzo, spec: dict, y: float) -> float:
    """Bandas apiladas: fronteras de confianza o niveles."""
    for i, capa in enumerate(spec["capas"]):
        fondo, borde = _color(capa.get("color", "neutro"))
        izq = 190
        der = UTIL - izq - 36
        alto_izq = _alto(capa["titulo"], izq - 16, 15, True)
        alto_der = sum(_alto(t, der - 14, 13.5) + 4 for t in capa["items"])
        alto = max(alto_izq, alto_der) + 22
        l.caja(MARGEN, y, UTIL, alto, fondo, borde)
        l.caja(MARGEN, y, 7, alto, borde, borde, 3)
        l.parrafo(MARGEN + 18, y + 10, capa["titulo"], izq - 16, 15, TINTA, True)
        iy = y + 10
        for item in capa["items"]:
            l.texto(MARGEN + izq + 14, iy + 13.5, "•", 13.5, borde, True)
            iy += l.parrafo(MARGEN + izq + 26, iy, item, der, 13.5, TINTA2) + 4
        y += alto + (22 if spec.get("flechas") else 10)
        if spec.get("flechas") and i < len(spec["capas"]) - 1:
            l.linea(ANCHO / 2, y - 21, ANCHO / 2, y - 3)
    return y


def barras(l: Lienzo, spec: dict, y: float) -> float:
    """Barras horizontales para cifras medidas; la procedencia va en la nota."""
    datos = spec["barras"]
    maximo = spec.get("max") or max(b["valor"] for b in datos)
    if maximo <= 0:
        raise ErrorGrafico("«barras» necesita un máximo positivo")
    col, ancho_barra = 230, UTIL - 230 - 90
    for b in datos:
        if not 0 <= b["valor"] <= maximo:
            raise ErrorGrafico(f"valor fuera de escala: {b['etiqueta']}")
        _, borde = _color(b.get("color", "dato"))
        alto_etq = _alto(b["etiqueta"], col - 10, 13.5)
        alto = max(alto_etq, 24)
        l.parrafo(MARGEN, y + (alto - alto_etq) / 2, b["etiqueta"], col - 10, 13.5, TINTA)
        l.caja(MARGEN + col, y + alto / 2 - 9, ancho_barra, 18, "#eef1f4", "#eef1f4", 4)
        largo = ancho_barra * b["valor"] / maximo
        if largo > 0:
            l.caja(MARGEN + col, y + alto / 2 - 9, max(largo, 3), 18, borde, borde, 4)
        l.texto(MARGEN + col + ancho_barra + 10, y + alto / 2 + 5, b.get("texto", b["valor"]), 13.5, TINTA, True)
        y += alto + 10
    return y


def tabla(l: Lienzo, spec: dict, y: float) -> float:
    """Tabla compacta; «anchos» son proporciones."""
    cab, filas = spec["columnas"], spec["filas"]
    anchos = spec.get("anchos") or [1] * len(cab)
    if len(anchos) != len(cab) or any(len(f) != len(cab) for f in filas):
        raise ErrorGrafico("«tabla»: todas las filas deben tener tantas celdas como columnas")
    anchos = [UTIL * a / sum(anchos) for a in anchos]
    colores = spec.get("colores_fila") or []
    for n, fila in enumerate([cab] + filas):
        es_cab = n == 0
        alto = max(_alto(str(c), w - 16, 13.5, es_cab or i == 0)
                   for i, (c, w) in enumerate(zip(fila, anchos))) + 14
        fondo = "#e9edf1" if es_cab else "#ffffff"
        if not es_cab and n - 1 < len(colores) and colores[n - 1]:
            fondo = _color(colores[n - 1])[0]
        x = MARGEN
        for i, (celda, w) in enumerate(zip(fila, anchos)):
            l.caja(x, y, w, alto, fondo, LINEA, 0, 1)
            l.parrafo(x + 8, y + 6, str(celda), w - 16, 13.5, TINTA, es_cab or i == 0)
            x += w
        y += alto
    return y + 8


def _trazo(l: Lienzo, puntos: list, punteada: bool) -> None:
    d = " ".join(f"{x:.0f},{y:.0f}" for x, y in puntos)
    guiones = ' stroke-dasharray="5 4"' if punteada else ""
    l.partes.append(f'<polyline points="{d}" fill="none" stroke="{TINTA2}" stroke-width="1.8"'
                    f'{guiones} marker-end="url(#punta)"/>')


def _cruza(a: tuple, b: tuple, n: dict) -> bool:
    """¿El tramo horizontal o vertical a-b atraviesa la caja n?"""
    (x1, y1), (x2, y2) = a, b
    return (min(x1, x2) < n["x"] + n["w"] - 1 and max(x1, x2) > n["x"] + 1
            and min(y1, y2) < n["y"] + n["h"] - 1 and max(y1, y2) > n["y"] + 1)


def grafo(l: Lienzo, spec: dict, y: float) -> float:
    """Cajas en una rejilla (fila, col) con ramas, uniones y retornos por el margen."""
    columnas_, separacion = spec["columnas"], spec.get("separacion", 34)
    paso = UTIL / columnas_
    nodos: dict[str, dict] = {}
    for d in spec["nodos"]:
        ancho = d.get("ancho", 1)
        if d["id"] in nodos or d["col"] < 0 or d["col"] + ancho > columnas_ + 1e-6:
            raise ErrorGrafico(f"nodo repetido o fuera de la rejilla: {d['id']}")
        hueco = spec.get("hueco", 12)
        nodos[d["id"]] = dict(d, x=MARGEN + d["col"] * paso + hueco / 2, w=ancho * paso - hueco)
    for fila in sorted({n["fila"] for n in nodos.values()}):
        en_fila = sorted((n for n in nodos.values() if n["fila"] == fila), key=lambda n: n["x"])
        if any(a["x"] + a["w"] > b["x"] for a, b in zip(en_fila, en_fila[1:])):
            raise ErrorGrafico(f"cajas superpuestas en la fila {fila}")
        alto = max(_alto_bloque(n["w"], {**n, "id": ""}) for n in en_fila)
        for n in en_fila:
            n["y"], n["h"] = y, alto
        y += alto + separacion
    aristas = [a if isinstance(a, dict) else {"de": a[0], "a": a[1]} for a in spec["aristas"]]
    for n in nodos.values():
        _bloque(l, n["x"], n["y"], n["w"], {**n, "id": ""}, n["h"])
    etiquetas = []
    for a in aristas:
        o, d = nodos[a["de"]], nodos[a["a"]]
        ocx, dcx = o["x"] + o["w"] / 2, d["x"] + d["w"] / 2
        marca = None
        if a.get("lado") or d["fila"] < o["fila"]:
            lado = a.get("lado") or ("der" if ocx >= ANCHO / 2 else "izq")
            mx = ANCHO - 8 if lado == "der" else 8
            borde = (lambda n: n["x"] + n["w"]) if lado == "der" else (lambda n: n["x"])
            puntos = [(borde(o), o["y"] + o["h"] / 2), (mx, o["y"] + o["h"] / 2),
                      (mx, d["y"] + d["h"] / 2), (borde(d), d["y"] + d["h"] / 2)]
        elif d["fila"] == o["fila"]:
            cy = o["y"] + o["h"] / 2
            derecha = dcx > ocx
            puntos = [(o["x"] + (o["w"] if derecha else 0), cy), (d["x"] + (0 if derecha else d["w"]), cy)]
        else:
            lo = max(o["x"], d["x"]) + 10
            hi = min(o["x"] + o["w"], d["x"] + d["w"]) - 10
            x = dcx if lo <= dcx <= hi else ocx if lo <= ocx <= hi else None
            if x is not None:
                puntos = [(x, o["y"] + o["h"]), (x, d["y"])]
                marca = (x, (o["y"] + o["h"] + d["y"]) / 2)
            else:
                salidas = sum(1 for e in aristas if e["de"] == a["de"])
                medio = o["y"] + o["h"] + separacion / 2 if salidas > 1 else d["y"] - separacion / 2
                puntos = [(ocx, o["y"] + o["h"]), (ocx, medio), (dcx, medio), (dcx, d["y"])]
                marca = (dcx, (medio + d["y"]) / 2) if salidas > 1 else (ocx, (o["y"] + o["h"] + medio) / 2)
        for tramo in zip(puntos, puntos[1:]):
            for otro in nodos.values():
                if otro is not o and otro is not d and _cruza(*tramo, otro):
                    raise ErrorGrafico(f"la flecha {a['de']}→{a['a']} cruza la caja {otro['id']}")
        _trazo(l, puntos, a.get("punteada", False))
        if a.get("texto"):
            if marca is None:
                raise ErrorGrafico(f"{a['de']}→{a['a']}: una flecha lateral u horizontal no admite texto")
            etiquetas.append((marca, a["texto"]))
    for (x, ey), texto in etiquetas:
        w = ancho_texto(texto, 12, True) + 10
        x = min(max(x, MARGEN + w / 2), ANCHO - MARGEN - w / 2)
        l.caja(x - w / 2, ey - 9, w, 18, "#ffffff", "#ffffff", 4)
        l.texto(x, ey + 4, texto, 12, TINTA, True, "middle")
    return y - separacion + 8


def secuencia(l: Lienzo, spec: dict, y: float) -> float:
    """Mensajes en el tiempo entre participantes."""
    partes = spec["participantes"]
    ancho = UTIL / len(partes)
    alto_cab = max(_alto(p["titulo"], ancho - 24, 14, True) for p in partes) + 16
    centros = [MARGEN + ancho * (i + 0.5) for i in range(len(partes))]
    for p, cx in zip(partes, centros):
        fondo, borde = _color(p.get("color", "neutro"))
        l.caja(cx - ancho / 2 + 6, y, ancho - 12, alto_cab, fondo, borde)
        l.parrafo(cx, y + 7, p["titulo"], ancho - 24, 14, TINTA, True, "middle")
    inicio, y = y + alto_cab, y + alto_cab + 8
    mensajes = []
    for n, m in enumerate(spec["mensajes"], 1):
        o, d = centros[m["de"]], centros[m["a"]]
        texto = f"{n}. {m['texto']}"
        hueco = ancho - 16 if o == d else max(abs(d - o) - 12, ancho - 16)
        alto = _alto(texto, hueco, 12.5)
        mensajes.append((o, d, texto, hueco, y, alto, m.get("punteada", False)))
        y += alto + (30 if o == d else 22)
    for cx in centros:
        l.partes.append(f'<line x1="{cx:.0f}" y1="{inicio:.0f}" x2="{cx:.0f}" y2="{y:.0f}" '
                        f'stroke="{LINEA}" stroke-width="1.5" stroke-dasharray="3 4"/>')
    for o, d, texto, hueco, my, alto, punteada in mensajes:
        centro = min(max((o + d) / 2, MARGEN + hueco / 2), ANCHO - MARGEN - hueco / 2)
        l.caja(centro - hueco / 2, my, hueco, alto + 2, "#ffffff", "#ffffff", 3)
        l.parrafo(centro, my, texto, hueco, 12.5, TINTA, False, "middle")
        base = my + alto + 8
        if o == d:
            giro = -40 if o > ANCHO / 2 else 40
            _trazo(l, [(o, base), (o + giro, base), (o + giro, base + 12), (o, base + 12)], punteada)
        else:
            _trazo(l, [(o, base), (d, base)], punteada)
    return y + 4


TIPOS = {"flujo": flujo, "cadena": cadena, "columnas": columnas, "capas": capas,
         "barras": barras, "tabla": tabla, "grafo": grafo, "secuencia": secuencia}


def render(spec: dict) -> str:
    for campo in ("tipo", "titulo", "descripcion"):
        if not spec.get(campo):
            raise ErrorGrafico(f"falta «{campo}»")
    if spec["tipo"] not in TIPOS:
        raise ErrorGrafico(f"tipo desconocido: {spec['tipo']}")
    l = Lienzo()
    y = 14 + l.parrafo(MARGEN, 14, spec["titulo"], UTIL, 18, TINTA, True)
    if spec.get("subtitulo"):
        y += l.parrafo(MARGEN, y, spec["subtitulo"], UTIL, 13.5, TINTA2)
    y = TIPOS[spec["tipo"]](l, spec, y + 12)
    if spec.get("nota"):
        y += 4 + l.parrafo(MARGEN, y + 4, spec["nota"], UTIL, 12.5, TINTA2)
    alto = round(y + 14)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO}" height="{alto}" '
        f'viewBox="0 0 {ANCHO} {alto}" role="img" font-family="{FUENTE}">\n'
        f"<title>{escape(spec['titulo'])}</title>\n<desc>{escape(spec['descripcion'])}</desc>\n"
        '<defs><marker id="punta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
        f'markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{TINTA2}"/>'
        "</marker></defs>\n"
        # Fondo propio: legible también con GitHub en modo oscuro.
        f'<rect x="0.5" y="0.5" width="{ANCHO - 1}" height="{alto - 1}" rx="12" fill="#ffffff" '
        f'stroke="{LINEA}"/>\n' + "\n".join(l.partes) + "\n</svg>\n"
    )


# --------------------------------------------------------------------------
# Integración con los generadores
# --------------------------------------------------------------------------
_IMAGEN = re.compile(r"^!\[[^\]]*\]\((?:\.\./)*(assets/graficos/[\w.-]+\.svg)\)[ \t]*$", re.MULTILINE)


def como_bloques(markdown: str) -> str:
    """Cambia cada imagen de assets/graficos por un bloque que ya está en la caché.

    Así el gráfico viaja por el mismo camino que un diagrama: SVG incrustado en sitio,
    PDF y manual; PNG en PPTX y app. El hash del contenido invalida la caché al cambiar.
    """
    from mermaid_svg import CACHE, clave

    def cambiar(m: re.Match) -> str:
        svg = (RAIZ / m.group(1)).read_text(encoding="utf-8").strip()
        fuente = f"%% grafico {m.group(1)} {hashlib.sha256(svg.encode('utf-8')).hexdigest()[:12]}"
        destino = CACHE / f"{clave(fuente)}.svg"
        if not destino.is_file() or destino.read_text(encoding="utf-8") != svg:
            CACHE.mkdir(parents=True, exist_ok=True)
            destino.write_text(svg, encoding="utf-8", newline="\n")
        return f"```mermaid\n{fuente}\n```"

    return _IMAGEN.sub(cambiar, markdown)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="no escribe; falla si algo está desfasado")
    args = ap.parse_args()
    fallos, total = [], 0
    for ruta in sorted(FUENTES.glob("*.json")):
        destino = GRAFICOS / f"{ruta.stem}.svg"
        try:
            svg = render(json.loads(ruta.read_text(encoding="utf-8")))
        except (ErrorGrafico, KeyError, TypeError, ValueError) as exc:
            fallos.append(f"{ruta.name}: {exc}")
            continue
        total += 1
        actual = destino.read_text(encoding="utf-8") if destino.is_file() else None
        if actual != svg:
            if args.check:
                fallos.append(f"{destino.name} está desfasado: ejecute python scripts/graficos_svg.py")
            else:
                destino.write_text(svg, encoding="utf-8", newline="\n")
    huerfanos = {p.stem for p in GRAFICOS.glob("*.svg")} - {p.stem for p in FUENTES.glob("*.json")}
    fallos += [f"{n}.svg no tiene especificación en fuentes/" for n in sorted(huerfanos)]
    for f in fallos:
        print(f"FALLO: {f}")
    if not fallos:
        print(f"OK: {total} gráficos {'al día' if args.check else 'generados'}.")
    return 1 if fallos else 0


if __name__ == "__main__":
    raise SystemExit(main())
