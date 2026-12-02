"""¿Está corregido? Una corrección que pasa el caso reportado y falla el de al lado.

Inspirado en la secuencia SA-CORE-2026-017 → SA-CORE-2026-019 de Drupal
(noviembre de 2026): el segundo aviso explica que sitios en un estado de
instalación inusual o incompleto seguían expuestos tras el primero.

MODELO HIPOTÉTICO. No es el código ni el mecanismo de Drupal (el proyecto no
publica ese detalle aquí): es un instalador inventado para practicar cómo se
verifica una corrección sobre el ESPACIO de estados y no sobre un solo caso.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Sitio:
    marca_instalado: bool       # indicador que escribe el instalador al terminar
    hay_usuarios: bool          # ya existen cuentas
    hay_tablas: bool            # ya existe el esquema
    base_accesible: bool        # se puede consultar la base ahora
    operador_habilita: bool     # el operador activó el instalador a propósito


def permite_v0(s: Sitio) -> bool:
    """Original: si no PUEDE comprobar que está instalado, deja instalar (falla abierto)."""
    return not (s.base_accesible and s.marca_instalado)


def permite_v1(s: Sitio) -> bool:
    """Primer parche: bloquea también cuando la base no responde. Aún confía en una sola marca."""
    return s.base_accesible and not s.marca_instalado


def permite_v2(s: Sitio) -> bool:
    """Invariante: solo instala si el operador lo pide y NO hay rastro de un sitio previo."""
    return (s.operador_habilita and s.base_accesible
            and not (s.marca_instalado or s.hay_usuarios or s.hay_tablas))


def todos_los_estados() -> list[Sitio]:
    return [Sitio(*bits) for bits in product((False, True), repeat=5)]


def violaciones(politica) -> list[Sitio]:
    """Estados en los que se permite instalar sobre un sitio que ya tiene datos."""
    return [s for s in todos_los_estados() if politica(s) and (s.hay_usuarios or s.marca_instalado)]


def instalacion_legitima_posible(politica) -> bool:
    """La otra mitad de la prueba: la corrección no puede romper el uso normal."""
    return politica(Sitio(False, False, False, True, True))


def main() -> int:
    for nombre, politica in (("v0", permite_v0), ("v1", permite_v1), ("v2", permite_v2)):
        print(f"{nombre}: {len(violaciones(politica))} estados inseguros; "
              f"instalación legítima: {instalacion_legitima_posible(politica)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
