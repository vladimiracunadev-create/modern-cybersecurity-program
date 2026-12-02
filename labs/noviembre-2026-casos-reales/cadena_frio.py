"""Vigilar un proceso físico: controladores de refrigeración (noviembre de 2026).

El 2026-11-05 CISA, FBI, HHS, USDA y DOT advirtieron de actividad contra
sistemas de refrigeración industrial y cadena de frío (cambios de temperatura,
desescarche forzado y pérdida de visibilidad). Este módulo mide cuatro reglas
derivadas de sus mitigaciones sobre telemetría SINTÉTICA.

No habla ningún protocolo industrial ni se conecta a ningún equipo.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

RANGO_SEGURO = (-25.0, -15.0)              # consigna admisible de una cámara de congelado
ORIGENES_AUTORIZADOS = frozenset({"10.20.0.5"})  # estación del técnico
MAX_DESESCARCHES_DIA = 4
HUECO_MAXIMO = 30                           # minutos sin lectura


@dataclass(frozen=True)
class Registro:
    minuto: int
    unidad: str
    tipo: str            # "lectura", "consigna", "desescarche"
    valor: float = 0.0
    origen: str = ""
    malicioso: bool = False  # solo para medir


def generar(semilla: int = 3) -> list[Registro]:
    """Un día de dos cámaras; en ``camara-2`` alguien manipula a partir del minuto 600."""
    r = random.Random(semilla)  # nosec B311
    ev: list[Registro] = []
    for unidad in ("camara-1", "camara-2"):
        for t in range(0, 1440, 10):
            if unidad == "camara-2" and 900 <= t < 1000:
                continue  # pérdida de visibilidad
            ev.append(Registro(t, unidad, "lectura", round(-20 + r.uniform(-1, 1), 2)))
        ev += [Registro(t, unidad, "desescarche") for t in (120, 480, 840)]
    ev.append(Registro(300, "camara-1", "consigna", -19.0, "10.20.0.5"))
    ev.append(Registro(600, "camara-2", "consigna", 10.0, "203.0.113.50", True))
    ev += [Registro(t, "camara-2", "desescarche", origen="203.0.113.50", malicioso=True)
           for t in (610, 640, 670)]
    return sorted(ev, key=lambda e: (e.minuto, e.unidad, e.tipo))


def detectar(eventos: list[Registro]) -> list[tuple[str, str, int]]:
    """Devuelve (regla, unidad, minuto)."""
    alertas: list[tuple[str, str, int]] = []
    desescarches: dict[str, int] = {}
    ultima: dict[str, int] = {}
    for e in eventos:
        if e.tipo == "consigna" and not RANGO_SEGURO[0] <= e.valor <= RANGO_SEGURO[1]:
            alertas.append(("consigna-fuera-de-rango", e.unidad, e.minuto))
        if e.tipo == "consigna" and e.origen not in ORIGENES_AUTORIZADOS:
            alertas.append(("origen-no-autorizado", e.unidad, e.minuto))
        if e.tipo == "desescarche":
            desescarches[e.unidad] = desescarches.get(e.unidad, 0) + 1
            if desescarches[e.unidad] == MAX_DESESCARCHES_DIA + 1:
                alertas.append(("exceso-de-desescarches", e.unidad, e.minuto))
        if e.tipo == "lectura":
            if e.unidad in ultima and e.minuto - ultima[e.unidad] > HUECO_MAXIMO:
                alertas.append(("perdida-de-visibilidad", e.unidad, e.minuto))
            ultima[e.unidad] = e.minuto
    return alertas


def main() -> int:
    for alerta in detectar(generar()):
        print(*alerta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
