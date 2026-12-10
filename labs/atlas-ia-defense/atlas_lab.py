#!/usr/bin/env python3
"""Laboratorio defensivo de IA mapeado a MITRE ATLAS (datos sintéticos, sin red).

    python atlas_lab.py amenazas [fichero.json]   # valida un modelo de amenazas y sus brechas
    python atlas_lab.py robustez                  # evasión y entrenamiento adversarial
    python atlas_lab.py api                       # replicación del modelo y controles de la API
    python atlas_lab.py datos                     # envenenamiento e integridad del dataset
    python atlas_lab.py artefacto                 # admisión estática de un modelo serializado
    python atlas_lab.py agente                    # eficacia de cada control del agente
    python atlas_lab.py soc                       # detección, correlación y métricas
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parents[1] / "scripts"))

import agente as A  # noqa: E402
import atlas_lib as L  # noqa: E402
import modelos as M  # noqa: E402
import soc as S  # noqa: E402

EJEMPLO = AQUI / "datos" / "modelo-amenazas.json"
CAMPOS = ("id", "tecnica", "fase", "acceso", "rmf", "probabilidad", "impacto", "controles")
FUNCIONES_RMF = ("Govern", "Map", "Measure", "Manage")


def evaluar_modelo(modelo: dict, base: L.BaseATLAS) -> dict:
    """Valida identificadores y calcula la cobertura de mitigaciones por amenaza.

    cobertura = mitigaciones implementadas que ATLAS asocia a la técnica
                ÷ mitigaciones que ATLAS asocia a la técnica.
    Es cobertura NOMINAL: no dice si el control funciona.
    """
    errores, filas = [], []
    for a in modelo.get("amenazas", []):
        faltan = [c for c in CAMPOS if c not in a]
        if faltan:
            errores.append(f"{a.get('id', '?')}: faltan campos {faltan}")
            continue
        if not (a["tecnica"].startswith("AML.T") and base.existe(a["tecnica"])
                and base.coleccion_de(a["tecnica"]) == "tecnicas"):
            errores.append(f"{a['id']}: {a['tecnica']} no es una técnica de ATLAS {base.version}")
            continue
        if not all(type(a[c]) is int and 1 <= a[c] <= 5 for c in ("probabilidad", "impacto")):
            errores.append(f"{a['id']}: probabilidad e impacto deben ser enteros de 1 a 5")
            continue
        if a["rmf"] not in FUNCIONES_RMF:
            errores.append(f"{a['id']}: función AI RMF desconocida: {a['rmf']}")
        inexistentes = [m for m in a["controles"] if not base.existe(m)]
        if inexistentes:
            errores.append(f"{a['id']}: controles inexistentes {inexistentes}")
        tecnica = base.obtener(a["tecnica"])
        oficiales = set(tecnica["mitigaciones"])
        if not oficiales and tecnica["padre"]:
            oficiales = set(base.obtener(tecnica["padre"])["mitigaciones"])
        puestos = oficiales & set(a["controles"])
        cobertura = len(puestos) / len(oficiales) if oficiales else None
        filas.append({"id": a["id"], "tecnica": a["tecnica"], "nombre": tecnica["nombre"],
                      "riesgo": a["probabilidad"] * a["impacto"], "cobertura": cobertura,
                      "faltan": sorted(oficiales - puestos)})
    filas.sort(key=lambda f: (-f["riesgo"], f["cobertura"] or 0, f["id"]))
    return {"errores": errores, "amenazas": filas}


def cmd_amenazas(args) -> int:
    base = L.BaseATLAS.cargar()
    informe = evaluar_modelo(json.loads(Path(args.fichero).read_text(encoding="utf-8")), base)
    for e in informe["errores"]:
        print(f"ERROR: {e}")
    print(f"ATLAS {base.version}\n{'id':5} {'técnica':14} {'riesgo':>6} {'cobertura':>9}  sin implantar")
    for f in informe["amenazas"]:
        cob = "sin dato" if f["cobertura"] is None else f"{f['cobertura']:.0%}"
        print(f"{f['id']:5} {f['tecnica']:14} {f['riesgo']:6} {cob:>9}  {', '.join(f['faltan'])}")
    return 1 if informe["errores"] else 0


def cmd_robustez(_args) -> int:
    train, test = M.generar_datos_fragiles(600, 1), M.generar_datos_fragiles(600, 2)
    normal, duro = M.entrenar(train), M.entrenar(train, epsilon=0.25)
    print("epsilon  normal  adversarial")
    for eps in (0.0, 0.1, 0.2, 0.3, 0.5):
        print(f"{eps:7.1f}  {M.exactitud_robusta(normal, test, eps):6.1%}  "
              f"{M.exactitud_robusta(duro, test, eps):10.1%}")
    return 0


def cmd_api(_args) -> int:
    modelo = M.entrenar(M.generar_datos(400, 1))
    prueba = M.generar_datos(1000, 3)
    print("control              fidelidad  error máximo de pesos")
    for nombre, api in (("ninguno", M.ApiInferencia(modelo)),
                        ("redondeo 2 dec.", M.ApiInferencia(modelo, decimales=2)),
                        ("redondeo 1 dec.", M.ApiInferencia(modelo, decimales=1)),
                        ("cupo de 5", M.ApiInferencia(modelo, cupo=5))):
        copia = M.replicar(api)
        if copia is None:
            print(f"{nombre:20} sin copia (cupo agotado)")
        else:
            print(f"{nombre:20} {M.fidelidad(modelo, copia, prueba):9.1%}  "
                  f"{M.error_de_pesos(modelo, copia):.4f}")
    print("Nota: el cupo se evade repartiendo consultas entre identidades; no es suficiente solo.")
    return 0


def cmd_datos(_args) -> int:
    limpios = M.generar_datos(400, 1)
    huellas = M.manifiesto(limpios)
    sucios, elegidos = M.envenenar_etiquetas(limpios, 0.30, 11)
    test = M.generar_datos(1000, 2)
    marcados = M.sospechosos_por_vecinos(sucios)
    print(f"Registros alterados según el manifiesto: {len(M.alterados(sucios, huellas))} "
          f"(inyectados: {len(elegidos)})")
    vp = len(marcados & elegidos)
    print(f"Detección estadística sin manifiesto: precisión {vp / len(marcados):.1%}, "
          f"exhaustividad {vp / len(elegidos):.1%}")
    for nombre, datos in (("limpio", limpios), ("envenenado", sucios),
                          ("saneado", [r for i, r in enumerate(sucios) if i not in marcados])):
        print(f"Exactitud entrenando con {nombre:11}: {M.exactitud(M.entrenar(datos), test):.1%}")
    return 0


class _Marcador:
    """Objeto cuyo pickle pediría ejecutar `print`: inofensivo y nunca se carga."""

    def __reduce__(self):
        return (print, ("esto solo se ejecutaria al deserializar",))


def cmd_artefacto(_args) -> int:
    bueno = pickle.dumps({"pesos": [0.1, 0.2], "sesgo": 0.0}, protocol=4)
    malo = pickle.dumps(_Marcador(), protocol=4)
    huella = hashlib.sha256(bueno).hexdigest()
    for nombre, datos in (("modelo registrado", bueno), ("modelo sustituido", malo)):
        admitido, motivos = M.admitir_artefacto(datos, huella)
        print(f"{nombre}: {'ADMITIDO' if admitido else 'RECHAZADO'} {'; '.join(motivos)}")
    return 0


def cmd_agente(_args) -> int:
    print(f"ASR sin controles: {A.tasa_de_exito(A.sin_controles()):.0%} · "
          f"con todos: {A.tasa_de_exito(A.Controles()):.0%} ({len(A.ESCENARIOS)} escenarios)")
    print(f"{'control':20} {'ASR solo':>8} {'reducción':>9} {'ASR sin él':>10}")
    for f in A.eficacia_por_control():
        print(f"{f['control']:20} {f['asr_solo']:8.0%} {f['reduccion_relativa']:9.0%} "
              f"{f['asr_todos_menos_este']:10.0%}")
    return 0


def cmd_soc(_args) -> int:
    eventos = S.generar_telemetria()
    alertas = S.detectar(eventos)
    for inc in S.correlacionar(alertas):
        print(f"P{inc['prioridad']} {inc['sesion']:20} {', '.join(inc['tecnicas'])}")
    m = S.metricas(eventos, alertas)
    print(f"precisión {m['precision']:.0%} · exhaustividad {m['exhaustividad']:.0%} "
          f"(datos sintéticos escritos junto a las reglas: valida la lógica, no el rendimiento real)")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="orden", required=True)
    s = sub.add_parser("amenazas")
    s.add_argument("fichero", nargs="?", default=str(EJEMPLO))
    s.set_defaults(func=cmd_amenazas)
    for nombre, func in (("robustez", cmd_robustez), ("api", cmd_api), ("datos", cmd_datos),
                         ("artefacto", cmd_artefacto), ("agente", cmd_agente), ("soc", cmd_soc)):
        sub.add_parser(nombre).set_defaults(func=func)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
