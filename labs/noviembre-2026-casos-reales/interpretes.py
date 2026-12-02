"""Datos que acaban siendo instrucciones: dos modelos defensivos.

1. Una herramienta MCP que genera claves SSH construyendo una línea de shell
   (mecanismo descrito por mittwald en su postmortem del 2026-11-25).
2. Un despachador que elige el manejador según un nombre que escribe el remitente
   (familia de FreeSWITCH, CVE-2026-116779).

NADA SE EJECUTA: las funciones devuelven lo que haría un servidor ingenuo para
que se pueda razonar y probar. No reproducen el código de ningún producto.
"""
from __future__ import annotations

import re

# --------------------------------------------------------------- herramienta MCP

RUTA_CLAVE = "/tmp/clave-demo"  # nosec B108


def linea_vulnerable(comentario: str, frase: str) -> str:
    """Interpola dos argumentos de la herramienta dentro de una línea de shell.

    Las comillas dobles NO protegen: el shell sigue evaluando ``$(...)`` y las
    comillas invertidas dentro de ellas, y una comilla en el dato las cierra.
    """
    return f'ssh-keygen -t ed25519 -f {RUTA_CLAVE} -C "{comentario}" -N "{frase}"'


def peligros_en_linea(linea: str) -> list[str]:
    """Modelo mínimo de un shell POSIX: qué fragmentos dejarían de ser texto.

    Recorre la línea llevando el estado de las comillas. Devuelve una lista con
    ``sustitucion`` (``$(`` o comilla invertida fuera de comillas simples) y
    ``separador`` (``; | &`` o salto de línea fuera de toda comilla).
    """
    estado = None  # None, "'" o '"'
    hallazgos: list[str] = []
    i = 0
    while i < len(linea):
        c = linea[i]
        if c == "\\" and estado != "'":
            i += 2
            continue
        if estado == "'":
            estado = None if c == "'" else "'"
        elif c == "`" or linea.startswith("$(", i):
            hallazgos.append("sustitucion")
        elif c == '"':
            estado = None if estado == '"' else '"'
        elif c == "'" and estado is None:
            estado = "'"
        elif estado is None and c in ";|&\n":
            hallazgos.append("separador")
        i += 1
    return hallazgos


COMENTARIO_VALIDO = re.compile(r"[A-Za-z0-9][A-Za-z0-9._@ -]{0,63}")


def argv_seguro(comentario: str, frase: str) -> tuple[list[str] | None, str]:
    """Devuelve la lista de argumentos para ejecutar SIN shell, o ``None``.

    Dos defensas independientes: no hay intérprete que reinterprete los datos
    (cada elemento llega entero al programa) y el comentario pasa una lista
    blanca que además impide empezar por ``-``.

    Límite honesto: una frase pasada en ``argv`` es visible en la lista de
    procesos. Generar la clave con una biblioteca criptográfica evita ambas cosas.
    """
    if not COMENTARIO_VALIDO.fullmatch(comentario):
        return None, "comentario fuera de la lista blanca"
    if "\x00" in frase or not 12 <= len(frase) <= 128:
        return None, "frase de paso no válida (12 a 128 caracteres, sin NUL)"
    return ["ssh-keygen", "-t", "ed25519", "-f", RUTA_CLAVE, "-C", comentario, "-N", frase], "ok"


# ------------------------------------------------- despachador de "protocolos"

MANEJADORES = ("sip", "conferencia", "api")  # "api" ejecuta órdenes administrativas
ALCANZABLES_POR_MENSAJES = frozenset({"sip", "conferencia"})


def despachar_vulnerable(destino: str) -> tuple[str, str]:
    """El remitente escribe ``protocolo+resto`` y elige cualquier manejador registrado."""
    protocolo, signo, resto = destino.partition("+")
    if signo and protocolo in MANEJADORES:
        return protocolo, resto
    return "sip", destino


def despachar_seguro(destino: str) -> tuple[str, str] | None:
    """Solo los manejadores pensados para entrada externa; lo demás se rechaza (falla cerrado)."""
    protocolo, resto = despachar_vulnerable(destino)
    if protocolo not in ALCANZABLES_POR_MENSAJES:
        return None
    return protocolo, resto
