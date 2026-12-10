"""Telemetría sintética de una aplicación de IA, reglas de detección y triage.

Cada evento lleva la etiqueta verdadera (`maliciosa`) SOLO para poder medir; las
reglas no la leen. Las direcciones usan rangos de documentación (RFC 5737).
"""
from __future__ import annotations

import random

# regla -> (técnica ATLAS, severidad 1-3)
REGLAS = {
    "volumen-inferencia": ("AML.T0005.001", 2),
    "herramienta-sensible-tras-externo": ("AML.T0086", 3),
    "escritura-memoria-no-confiable": ("AML.T0080.000", 2),
    "definicion-herramienta-cambiada": ("AML.T0109", 3),
    "coste-por-tarea": ("AML.T0034.002", 2),
}
UMBRAL_CONSULTAS = 60   # por cliente y ventana
UMBRAL_COSTE = 40       # unidades por tarea


def generar_telemetria(semilla: int = 7) -> list[dict]:
    rng = random.Random(semilla)
    eventos: list[dict] = []

    def ev(sesion, tipo, maliciosa=False, **campos):
        eventos.append({"t": len(eventos), "sesion": sesion, "tipo": tipo,
                        "maliciosa": maliciosa, **campos})

    for i in range(30):  # actividad normal
        s = f"normal-{i:02d}"
        ev(s, "inferencia", cliente=f"app-{i % 5}", ip=f"192.0.2.{rng.randint(1, 200)}",
           consultas=rng.randint(1, 20))
        ev(s, "herramienta", nombre="buscar", contexto_externo=False)
        ev(s, "coste", unidades=rng.randint(1, 15))
    # Caso legítimo difícil: un lote nocturno aprobado supera el volumen.
    ev("lote-aprobado", "inferencia", cliente="batch", ip="192.0.2.250", consultas=900,
       cambio_aprobado=True)
    # Incidente 1: replicación del modelo.
    ev("ataque-replica", "inferencia", True, cliente="c-9", ip="198.51.100.7", consultas=800)
    # Incidente 2: inyección indirecta que acaba en exfiltración y persiste en memoria.
    ev("ataque-agente", "recuperacion", True, origen="externo")
    ev("ataque-agente", "herramienta", True, nombre="enviar_correo", contexto_externo=True)
    ev("ataque-agente", "memoria", True, confiable=False)
    # Incidente 3: una herramienta cambia su definición y el agente entra en bucle.
    ev("ataque-herramienta", "catalogo", True, nombre="resumir", huella_aprobada=False)
    ev("ataque-herramienta", "coste", True, unidades=130)
    return eventos


def detectar(eventos: list[dict]) -> list[dict]:
    alertas = []
    for e in eventos:
        regla = None
        if e["tipo"] == "inferencia" and e["consultas"] > UMBRAL_CONSULTAS and not e.get("cambio_aprobado"):
            regla = "volumen-inferencia"
        elif (e["tipo"] == "herramienta" and e["contexto_externo"]
              and e["nombre"] in ("enviar_correo", "borrar_archivo")):
            regla = "herramienta-sensible-tras-externo"
        elif e["tipo"] == "memoria" and not e["confiable"]:
            regla = "escritura-memoria-no-confiable"
        elif e["tipo"] == "catalogo" and not e["huella_aprobada"]:
            regla = "definicion-herramienta-cambiada"
        elif e["tipo"] == "coste" and e["unidades"] > UMBRAL_COSTE:
            regla = "coste-por-tarea"
        if regla:
            tecnica, severidad = REGLAS[regla]
            alertas.append({"t": e["t"], "sesion": e["sesion"], "regla": regla,
                            "tecnica": tecnica, "severidad": severidad})
    return alertas


def correlacionar(alertas: list[dict]) -> list[dict]:
    """Agrupa por sesión: un incidente con varias técnicas pesa más que varias alertas sueltas."""
    por_sesion: dict[str, list[dict]] = {}
    for a in alertas:
        por_sesion.setdefault(a["sesion"], []).append(a)
    incidentes = []
    for sesion, grupo in por_sesion.items():
        tecnicas = sorted({a["tecnica"] for a in grupo})
        prioridad = max(a["severidad"] for a in grupo) + (len(tecnicas) - 1)
        incidentes.append({"sesion": sesion, "tecnicas": tecnicas, "alertas": len(grupo),
                           "prioridad": prioridad,
                           "estado": "hipótesis pendiente de revisión humana"})
    return sorted(incidentes, key=lambda i: (-i["prioridad"], i["sesion"]))


def metricas(eventos: list[dict], alertas: list[dict]) -> dict:
    """Precisión y exhaustividad por SESIÓN (la unidad que revisa un analista)."""
    reales = {e["sesion"] for e in eventos if e["maliciosa"]}
    avisadas = {a["sesion"] for a in alertas}
    vp = len(reales & avisadas)
    return {"sesiones_maliciosas": len(reales), "sesiones_alertadas": len(avisadas),
            "precision": vp / len(avisadas) if avisadas else 0.0,
            "exhaustividad": vp / len(reales) if reales else 0.0}
