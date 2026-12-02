"""El comportamiento REAL de tres mecanismos del mes, con cargas inofensivas.

Los demás módulos modelan decisiones. Este ejecuta de verdad, en tu equipo y sin
red, lo que esos modelos afirman:

1. un shell sustituye órdenes dentro de comillas dobles; sin shell, no;
2. Python ejecuta al añadir un directorio las líneas ``import`` de sus ``.pth``;
3. XInclude es una función aparte: incluye archivos sin ningún DOCTYPE.

La "carga" es siempre una marca de texto. Todo ocurre en un directorio temporal
que se borra. No se prueba ningún producto de terceros.

    python reales.py
"""
from __future__ import annotations

import shutil
import subprocess  # nosec B404
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementInclude, ElementTree  # nosec B405

DATO = "equipo-$(printf %s EJECUTADO)"  # inofensivo: solo imprime una palabra


def con_shell(dato: str = DATO) -> str | None:
    """Interpola el dato en una línea y la entrega a ``sh``. ``None`` si no hay shell POSIX."""
    sh = shutil.which("sh")
    if sh is None:
        return None
    return subprocess.run([sh, "-c", f'printf %s "{dato}"'], capture_output=True, text=True,  # nosec B603
                          timeout=20, check=True).stdout


def sin_shell(dato: str = DATO) -> str:
    """El mismo dato como argumento: llega entero, sin que nadie lo interprete."""
    programa = "import sys; sys.stdout.write(sys.argv[1])"
    return subprocess.run([sys.executable, "-c", programa, dato], capture_output=True, text=True,  # nosec B603
                          timeout=20, check=True).stdout


def pth_se_ejecuta() -> str:
    """Crea un ``.pth`` en una carpeta temporal y pide a Python que la registre."""
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "marca.pth").write_text("import sys; sys.stdout.write('PTH-EJECUTADO')\n", encoding="utf-8")
        programa = "import site, sys; site.addsitedir(sys.argv[1])"
        return subprocess.run([sys.executable, "-I", "-c", programa, d], capture_output=True, text=True,  # nosec B603
                              timeout=20, check=True).stdout


def xinclude(resolver: bool) -> str:
    """Un documento SIN DOCTYPE que pide incluir un archivo. Solo entra si se procesa XInclude."""
    with tempfile.TemporaryDirectory() as d:
        secreto = Path(d) / "interno.txt"
        secreto.write_text("DATO-INTERNO", encoding="utf-8")
        documento = ('<consulta xmlns:xi="http://www.w3.org/2001/XInclude">'
                     '<xi:include href="interno.txt" parse="text"/></consulta>')
        raiz = ElementTree.fromstring(documento)  # nosec B314 - documento construido aquí
        if resolver:
            def cargar(href, parse, encoding=None):
                return (Path(d) / href).read_text(encoding="utf-8")
            ElementInclude.include(raiz, loader=cargar)
        return "".join(raiz.itertext())


def main() -> int:
    print("con shell :", con_shell() or "(no hay 'sh' en este sistema)")
    print("sin shell :", sin_shell())
    print("pth       :", pth_se_ejecuta())
    print("XInclude sin procesar:", repr(xinclude(False)))
    print("XInclude procesado   :", repr(xinclude(True)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
