"""Detecciones derivadas de los incidentes de noviembre de 2026, medidas dos veces.

1. En Python puro (sin red), para entender la lógica y probarla en CI.
2. Contra el Elasticsearch del laboratorio (``--elastic``), con consultas DSL y EQL.

Todos los eventos son SINTÉTICOS (rangos de documentación, nombres ``.test``).
El campo ``etiqueta.maliciosa`` solo sirve para medir: ninguna regla lo lee.

    python noviembre.py                 # genera y evalúa en Python
    python noviembre.py --elastic       # además carga y consulta en 127.0.0.1:9200
    python noviembre.py --exportar DIR  # escribe el NDJSON y las consultas
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

ES = "http://127.0.0.1:9200"
INDICE = "eventos-noviembre"
BASE = dt.datetime(2026, 11, 20, 8, 0, tzinfo=dt.timezone.utc)
RANGO = (-25.0, -15.0)
ORIGEN_FRIO = "10.20.0.5"
UMBRAL_WEBHOOK = 20


def _ev(i: int, segundo: int, accion: str, malicioso: bool = False, **campos) -> dict:
    return {"_id": f"e{i:04d}", "@timestamp": (BASE + dt.timedelta(seconds=segundo)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event": {"action": accion, "category": "host"}, "etiqueta": {"maliciosa": malicioso}, **campos}


def generar() -> list[dict]:
    """Actividad normal con casos legítimos que se parecen al ataque, más los episodios."""
    ev: list[dict] = []

    def add(segundo, accion, malicioso=False, **campos):
        ev.append(_ev(len(ev), segundo, accion, malicioso, **campos))

    # 1) shell lanzada por un servicio (servidor de herramientas) frente a un compilador legítimo
    add(10, "process_start", service={"name": "ci-builder"}, process={"name": "sh", "parent": {"name": "node"}})
    for k in range(5):
        add(20 + k, "process_start", service={"name": "api-herramientas"},
            process={"name": "node", "parent": {"name": "node"}})
    add(100, "process_start", True, service={"name": "api-herramientas"},
        process={"name": "sh", "parent": {"name": "node"}})
    # 2) cambios de webhook: uso normal frente a barrido de direcciones internas
    for k in range(6):
        add(200 + k * 30, "webhook_update", user={"name": "integradora"}, url={"domain": "hooks.ejemplo.test"},
            destino={"interno": False})
    for k in range(40):
        add(600 + k, "webhook_update", True, user={"name": "cuenta-nueva"}, url={"domain": f"10.0.{k}.1"},
            destino={"interno": True})
    # 3) CI: cambio de flujo normal y cambio con reversión inmediata y borrado de la ejecución
    add(900, "push", user={"name": "dev-a"}, git={"branch": "chore/pipeline"}, ci={"toca_flujos": True})
    add(5000, "revert", user={"name": "dev-a"}, git={"branch": "chore/pipeline"}, ci={"toca_flujos": True})
    add(1000, "push", True, user={"name": "dev-b"}, git={"branch": "chore/a1b2c3d4"}, ci={"toca_flujos": True})
    add(1045, "revert", True, user={"name": "dev-b"}, git={"branch": "chore/a1b2c3d4"}, ci={"toca_flujos": True})
    add(1050, "workflow_run_deleted", True, user={"name": "dev-b"}, git={"branch": "chore/a1b2c3d4"})
    # 4) Python que sale a un recolector (indicador publicado para agent-framework)
    add(1200, "network_connection", process={"name": "python3"}, destination={"domain": "pypi.ejemplo.test"})
    add(1210, "network_connection", True, process={"name": "python3"}, destination={"domain": "webhook.site"})
    # 5) administración sin autenticación a través de un proxy local
    add(1300, "admin_api", source={"ip": "127.0.0.1"}, auth={"metodo": "token"}, http={"reenviada_por_proxy": False})
    add(1310, "admin_api", True, source={"ip": "127.0.0.1"}, auth={"metodo": "ninguno"},
        http={"reenviada_por_proxy": True})
    # 6) cadena de frío
    add(1400, "setpoint_change", source={"ip": ORIGEN_FRIO}, frio={"consigna": -19.0})
    add(1500, "setpoint_change", True, source={"ip": "203.0.113.50"}, frio={"consigna": 10.0})
    return ev


# ------------------------------------------------------------- reglas en Python

def _get(e: dict, ruta: str):
    for parte in ruta.split("."):
        e = e.get(parte, {}) if isinstance(e, dict) else {}
    return None if e == {} else e


def regla_shell(ev, afinada: bool = True) -> set[str]:
    out = set()
    for e in ev:
        if (_get(e, "event.action") == "process_start" and _get(e, "process.name") in ("sh", "bash")
                and _get(e, "process.parent.name") == "node"
                and not (afinada and _get(e, "service.name") == "ci-builder")):
            out.add(e["_id"])
    return out


def regla_webhook(ev) -> set[str]:
    por_usuario: dict[str, list[str]] = defaultdict(list)
    for e in ev:
        if _get(e, "event.action") == "webhook_update" and _get(e, "destino.interno") is True:
            por_usuario[_get(e, "user.name")].append(e["_id"])
    return {i for ids in por_usuario.values() if len(ids) >= UMBRAL_WEBHOOK for i in ids}


def regla_ida_y_vuelta(ev, segundos: int = 300) -> set[str]:
    out = set()
    orden = sorted(ev, key=lambda e: e["@timestamp"])
    for a in orden:
        if _get(a, "event.action") != "push" or _get(a, "ci.toca_flujos") is not True:
            continue
        t0 = dt.datetime.fromisoformat(a["@timestamp"].replace("Z", "+00:00"))
        for b in orden:
            t1 = dt.datetime.fromisoformat(b["@timestamp"].replace("Z", "+00:00"))
            if (_get(b, "event.action") == "revert" and _get(b, "user.name") == _get(a, "user.name")
                    and _get(b, "git.branch") == _get(a, "git.branch") and 0 <= (t1 - t0).total_seconds() <= segundos):
                out |= {a["_id"], b["_id"]}
    return out


def regla_borrado(ev) -> set[str]:
    return {e["_id"] for e in ev if _get(e, "event.action") == "workflow_run_deleted"}


def regla_recolector(ev) -> set[str]:
    return {e["_id"] for e in ev if _get(e, "process.name") == "python3"
            and _get(e, "destination.domain") == "webhook.site"}


def regla_admin_sin_auth(ev) -> set[str]:
    return {e["_id"] for e in ev if _get(e, "event.action") == "admin_api" and _get(e, "auth.metodo") == "ninguno"}


def regla_frio(ev) -> set[str]:
    return {e["_id"] for e in ev if _get(e, "event.action") == "setpoint_change"
            and (not RANGO[0] <= _get(e, "frio.consigna") <= RANGO[1] or _get(e, "source.ip") != ORIGEN_FRIO)}


# ------------------------------------------------------- las mismas en Elastic

def _t(campo, valor):
    return {"term": {campo: valor}}


CONSULTAS: dict[str, dict] = {
    "shell": {"tipo": "dsl", "cuerpo": {"query": {"bool": {
        "filter": [_t("event.action", "process_start"), {"terms": {"process.name": ["sh", "bash"]}},
                   _t("process.parent.name", "node")],
        "must_not": [_t("service.name", "ci-builder")]}}}},
    "webhook": {"tipo": "agregacion", "cuerpo": {"size": 0, "query": {"bool": {"filter": [
        _t("event.action", "webhook_update"), _t("destino.interno", True)]}},
        "aggs": {"u": {"terms": {"field": "user.name", "min_doc_count": UMBRAL_WEBHOOK},
                       "aggs": {"ids": {"top_hits": {"size": 100, "_source": False}}}}}}},
    "ida_y_vuelta": {"tipo": "eql", "cuerpo": {"query": (
        'sequence by user.name, git.branch with maxspan=5m '
        '[any where event.action == "push" and ci.toca_flujos == true] '
        '[any where event.action == "revert"]')}},
    "borrado": {"tipo": "dsl", "cuerpo": {"query": _t("event.action", "workflow_run_deleted")}},
    "recolector": {"tipo": "dsl", "cuerpo": {"query": {"bool": {"filter": [
        _t("process.name", "python3"), _t("destination.domain", "webhook.site")]}}}},
    "admin_sin_auth": {"tipo": "dsl", "cuerpo": {"query": {"bool": {"filter": [
        _t("event.action", "admin_api"), _t("auth.metodo", "ninguno")]}}}},
    "frio": {"tipo": "dsl", "cuerpo": {"query": {"bool": {
        "filter": [_t("event.action", "setpoint_change")],
        "should": [{"range": {"frio.consigna": {"lt": RANGO[0]}}}, {"range": {"frio.consigna": {"gt": RANGO[1]}}},
                   {"bool": {"must_not": [_t("source.ip", ORIGEN_FRIO)]}}],
        "minimum_should_match": 1}}}},
}
REGLAS = {"shell": regla_shell, "webhook": regla_webhook, "ida_y_vuelta": regla_ida_y_vuelta,
          "borrado": regla_borrado, "recolector": regla_recolector, "admin_sin_auth": regla_admin_sin_auth,
          "frio": regla_frio}

_K = {"type": "keyword"}
MAPEO = {"mappings": {"properties": {
    "@timestamp": {"type": "date"},
    "event": {"properties": {"action": _K, "category": _K}},
    "etiqueta": {"properties": {"maliciosa": {"type": "boolean"}}},
    "service": {"properties": {"name": _K}},
    "process": {"properties": {"name": _K, "parent": {"properties": {"name": _K}}}},
    "user": {"properties": {"name": _K}}, "url": {"properties": {"domain": _K}},
    "destino": {"properties": {"interno": {"type": "boolean"}}},
    "git": {"properties": {"branch": _K}}, "ci": {"properties": {"toca_flujos": {"type": "boolean"}}},
    "destination": {"properties": {"domain": _K}}, "source": {"properties": {"ip": {"type": "ip"}}},
    "auth": {"properties": {"metodo": _K}}, "http": {"properties": {"reenviada_por_proxy": {"type": "boolean"}}},
    "frio": {"properties": {"consigna": {"type": "float"}}},
}}}


def ndjson(ev: list[dict]) -> str:
    lineas = []
    for e in ev:
        lineas.append(json.dumps({"index": {"_id": e["_id"]}}))
        lineas.append(json.dumps({k: v for k, v in e.items() if k != "_id"}, ensure_ascii=False))
    return "\n".join(lineas) + "\n"


def _es(metodo: str, ruta: str, cuerpo=None, tipo: str = "application/json") -> dict:
    datos = None
    if cuerpo is not None:
        datos = (cuerpo if isinstance(cuerpo, str) else json.dumps(cuerpo)).encode("utf-8")
    req = urllib.request.Request(ES + ruta, data=datos, method=metodo, headers={"Content-Type": tipo})  # nosec B310
    with urllib.request.urlopen(req, timeout=30) as r:  # nosec B310
        return json.loads(r.read().decode("utf-8"))


def consultar_elastic(ev: list[dict]) -> dict[str, set[str]]:
    """Recrea el índice en el laboratorio local, carga los eventos y ejecuta cada consulta."""
    try:
        _es("DELETE", f"/{INDICE}")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    _es("PUT", f"/{INDICE}", MAPEO)
    if _es("POST", f"/{INDICE}/_bulk?refresh=true", ndjson(ev), "application/x-ndjson")["errors"]:
        raise RuntimeError("la carga devolvió errores")
    out: dict[str, set[str]] = {}
    for nombre, q in CONSULTAS.items():
        if q["tipo"] == "eql":
            r = _es("POST", f"/{INDICE}/_eql/search", q["cuerpo"])
            out[nombre] = {h["_id"] for s in r["hits"].get("sequences", []) for h in s["events"]}
        elif q["tipo"] == "agregacion":
            r = _es("POST", f"/{INDICE}/_search", q["cuerpo"])
            out[nombre] = {h["_id"] for b in r["aggregations"]["u"]["buckets"] for h in b["ids"]["hits"]["hits"]}
        else:
            r = _es("POST", f"/{INDICE}/_search", {**q["cuerpo"], "size": 500})
            out[nombre] = {h["_id"] for h in r["hits"]["hits"]}
    return out


def medir(ev: list[dict], ids: set[str]) -> dict:
    malos = {e["_id"] for e in ev if e["etiqueta"]["maliciosa"]}
    return {"alertas": len(ids), "verdaderos": len(ids & malos), "falsos": len(ids - malos)}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--elastic", action="store_true", help="cargar y consultar en el laboratorio local")
    p.add_argument("--exportar", type=Path, help="escribir NDJSON y consultas en esa carpeta")
    a = p.parse_args(argv)
    ev = generar()
    if a.exportar:
        a.exportar.mkdir(parents=True, exist_ok=True)
        (a.exportar / "eventos-noviembre.ndjson").write_text(ndjson(ev), encoding="utf-8", newline="\n")
        (a.exportar / "consultas-noviembre.json").write_text(
            json.dumps(CONSULTAS, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        return 0
    elastic = consultar_elastic(ev) if a.elastic else None
    discrepancias = 0
    for nombre, regla in REGLAS.items():
        ids = regla(ev)
        linea = f"{nombre:16} python={medir(ev, ids)}"
        if elastic is not None:
            igual = elastic[nombre] == ids
            discrepancias += not igual
            linea += f" elastic={medir(ev, elastic[nombre])} {'igual' if igual else 'DISTINTO'}"
        print(linea)
    print(f"{'shell sin afinar':16} python={medir(ev, regla_shell(ev, afinada=False))}")
    return 1 if discrepancias else 0


if __name__ == "__main__":
    sys.exit(main())
