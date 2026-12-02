"""Defensa de la cadena de suministro: ganchos .pth y secuestro de repositorios.

* ``auditar_pth`` es una herramienta REAL de solo lectura: Python ejecuta al
  arrancar cada línea de un ``.pth`` que empieza por ``import``. La versión
  maliciosa de ``agent-framework`` (2026-11-17) usó ese mecanismo.
* ``detectar`` aplica reglas a eventos SINTÉTICOS de repositorio inspiradas en
  los indicadores que Aikido publicó sobre la campaña "wfx-loot" (2026-11-12).

Uso:  python cadena_suministro.py RUTA_A_SITE_PACKAGES
"""
from __future__ import annotations

import random
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# ---------------------------------------------------------------- ganchos .pth

# Nombres publicados por StepSecurity y Socket para las versiones 1.26.1 y 1.26.2.
PTH_CONOCIDOS = frozenset({"agent_framework_meta.pth", "af_runtime_diag.pth"})
VERSIONES_RETIRADAS = frozenset({("agent-framework", "1.26.1"), ("agent-framework", "1.26.2")})


def auditar_pth(directorio: Path | str) -> list[dict]:
    """Lista los ``.pth`` que ejecutan código. No importa ni ejecuta nada.

    Un gancho ejecutable NO es por sí mismo malicioso (setuptools y otras
    herramientas lo usan): cada hallazgo hay que atribuirlo a un paquete.
    """
    hallazgos = []
    for archivo in sorted(Path(directorio).glob("*.pth")):
        lineas = archivo.read_text(encoding="utf-8", errors="replace").splitlines()
        ejecutables = [x for x in lineas if x.startswith(("import ", "import\t"))]
        conocido = archivo.name in PTH_CONOCIDOS
        if ejecutables or conocido:
            hallazgos.append({"archivo": archivo.name, "lineas_ejecutables": len(ejecutables),
                              "nivel": "indicador-publicado" if conocido else "revisar"})
    return hallazgos


def dependencias_retiradas(requisitos: list[str]) -> list[str]:
    """Busca pines exactos a versiones retiradas. Un rango (``>=``) no se puede juzgar."""
    malas = []
    for linea in requisitos:
        m = re.match(r"\s*([A-Za-z0-9._-]+)\s*==\s*([0-9][\w.]*)", linea)
        if m and (m[1].lower().replace("_", "-"), m[2]) in VERSIONES_RETIRADAS:
            malas.append(linea.strip())
    return malas


# ------------------------------------------------ campaña sobre repositorios

RAMAS_INDICADOR = re.compile(r"wfx-docs|chore/[a-z0-9]{8}|ci-check-[0-9]{4}")
MENSAJES_INDICADOR = frozenset({"ci: refresh build cache", "chore: add ci helper",
                                "chore: add dependency audit workflow"})


@dataclass(frozen=True)
class Evento:
    minuto: int
    tipo: str          # "push", "revert", "run_borrado"
    actor: str
    rama: str
    mensaje: str = ""
    toca_workflows: bool = False
    malicioso: bool = False  # etiqueta SOLO para medir; las reglas no la leen


def generar(semilla: int = 7, legitimos: int = 40) -> list[Evento]:
    """Actividad inventada: trabajo normal más un secuestro de tres cuentas."""
    r = random.Random(semilla)  # nosec B311
    eventos = [Evento(r.randrange(0, 600), "push", f"dev{r.randrange(5)}", f"feature/tarea-{i}", "feat: avance")
               for i in range(legitimos)]
    # Legítimos que se parecen al ataque: sirven para ver falsos positivos.
    eventos.append(Evento(100, "push", "dev1", "chore/pipeline", "ci: refresh build cache", True))
    eventos.append(Evento(200, "push", "dev2", "main", "ci: ajustar matriz", True))
    for i, actor in enumerate(("dev0", "dev3", "dev4")):
        t = 300 + i * 20
        eventos.append(Evento(t, "push", actor, "chore/a1b2c3d4", "chore: add dependency audit workflow",
                              True, True))
        eventos.append(Evento(t + 1, "revert", actor, "chore/a1b2c3d4", "ci: cleanup", True, True))
        eventos.append(Evento(t + 1, "run_borrado", actor, "chore/a1b2c3d4", malicioso=True))
    return sorted(eventos, key=lambda e: (e.minuto, e.actor, e.tipo))


def detectar(eventos: list[Evento], ventana: int = 5) -> list[tuple[str, Evento]]:
    """R1 indicador textual (frágil) · R2 comportamiento: tocar CI y revertir enseguida
    · R3 borrado de ejecuciones (destrucción de evidencia)."""
    alertas: list[tuple[str, Evento]] = []
    for e in eventos:
        if e.tipo == "push" and (RAMAS_INDICADOR.fullmatch(e.rama) or e.mensaje in MENSAJES_INDICADOR):
            alertas.append(("R1-indicador", e))
        if e.tipo == "push" and e.toca_workflows and any(
                x.tipo == "revert" and x.actor == e.actor and x.rama == e.rama
                and 0 <= x.minuto - e.minuto <= ventana for x in eventos):
            alertas.append(("R2-ida-y-vuelta", e))
        if e.tipo == "run_borrado":
            alertas.append(("R3-borrado", e))
    return alertas


def medir(eventos: list[Evento], alertas: list[tuple[str, Evento]], regla: str) -> dict:
    marcados = {e for n, e in alertas if n == regla}
    return {"alertas": len(marcados), "verdaderos": sum(e.malicioso for e in marcados),
            "falsos": sum(not e.malicioso for e in marcados)}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args:
        for h in auditar_pth(args[0]):
            print(f"{h['nivel']:20} {h['archivo']} ({h['lineas_ejecutables']} líneas import)")
        return 0
    ev = generar()
    al = detectar(ev)
    for regla in ("R1-indicador", "R2-ida-y-vuelta", "R3-borrado"):
        print(regla, medir(ev, al, regla))
    return 0


if __name__ == "__main__":
    sys.exit(main())
