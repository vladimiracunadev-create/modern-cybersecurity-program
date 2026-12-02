"""Triaje de los CVE incorporados a KEV en noviembre de 2026.

Reutiliza el código de octubre (``respaldo_y_triaje.triaje_del_mes``) y la tabla
de BOD 26-04 del laboratorio DevSecOps: solo cambia la instantánea de datos.

Uso:  python triaje.py [--interno]
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "labs" / "octubre-2026-casos-reales"))

import respaldo_y_triaje as octubre  # noqa: E402

INSTANTANEA = RAIZ / "knowledge" / "cve" / "2026-11" / "instantanea.json"


def filas(expuesto: bool = True) -> list[dict]:
    return octubre.triaje_del_mes(INSTANTANEA, expuesto=expuesto)


def main(argv: list[str] | None = None) -> int:
    expuesto = "--interno" not in (sys.argv[1:] if argv is None else argv)
    datos = filas(expuesto)
    print(octubre.resumen(datos))
    for f in datos:
        cvss = "-" if f["cvss_max"] is None else f["cvss_max"]
        print(f"{f['kev']}  {f['cve']:16} CVSS {cvss!s:4} EPSS {f['epss']:.3f}  {f['plazo_bod'] or 'sin SSVC'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
