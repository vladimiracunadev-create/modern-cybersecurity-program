#!/usr/bin/env python3
"""Inventario mensual completo de CVE (NVD paginado + EPSS + KEV) y matriz de cobertura.

Complementa a ``cve_mensual.py`` (que detalla los CVE incorporados a KEV) con las
tareas que aquel no cubre. La adquisición, el análisis y la integración curricular
van separadas: ninguna orden modifica clases.

* ``adquirir``     descarga TODOS los CVE publicados en el mes (API de NVD 2.0,
  paginada hasta agotar ``totalResults``), añade EPSS y marca KEV. Requiere red.
* ``estadisticas`` recalcula el resumen desde el inventario guardado (sin red).
* ``verificar``    integridad: duplicados, fechas fuera del mes, cuadre con el
  resumen y clases citadas en el mapa curricular (sin red; apta para CI).
* ``cobertura``    qué CVE detallados ya aparecen en cada clase (material
  existente) y propuesta por CWE para los no citados (sin red).

* ``contrastar``   compara las fechas de publicación del inventario (NVD) con las del
  registro oficial (volcado ``cvelistV5``) en los dos sentidos (sin red). El volcado
  se descarga a mano en ``knowledge/cve/original/`` y **no se versiona**.

Solo biblioteca estándar.

    python scripts/cve_inventario.py adquirir --mes 2026-11
    python scripts/cve_inventario.py verificar --mes 2026-11
    python scripts/cve_inventario.py cobertura --mes 2026-11
"""
from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NVD_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
EPSS_URL = "https://api.first.org/data/v1/epss"
KEV_URL = "https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json"
UA = "modern-cybersecurity-program-snapshot/1.0"
COLUMNAS = ["cve", "publicado", "modificado", "estado_nvd", "etiquetas", "cna", "cwe", "cvss_version",
            "cvss", "severidad", "cvss_fuente", "ssvc_explotacion", "fabricante", "producto",
            "epss", "epss_percentil", "kev_fecha", "referencia"]


def _get(url: str, timeout: int = 90, intentos: int = 5) -> dict:
    for n in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})  # nosec B310
            with urllib.request.urlopen(req, timeout=timeout) as r:  # nosec B310
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if n == intentos - 1:
                raise
            time.sleep(8 * (n + 1))
    raise RuntimeError("inalcanzable")


def carpeta(mes: str) -> Path:
    return RAIZ / "knowledge" / "cve" / mes


def limites(mes: str) -> tuple[str, str]:
    a, m = (int(x) for x in mes.split("-"))
    ultimo = calendar.monthrange(a, m)[1]
    return f"{mes}-01T00:00:00.000Z", f"{mes}-{ultimo:02d}T23:59:59.999Z"


def descargar_nvd(mes: str, pausa: float = 7.0) -> tuple[list[dict], int]:
    """Pagina hasta agotar ``totalResults`` (UTC, fecha ``published`` de NVD)."""
    ini, fin = limites(mes)
    filas: list[dict] = []
    inicio, total = 0, 1
    while inicio < total:
        q = urllib.parse.urlencode({"pubStartDate": ini, "pubEndDate": fin,
                                    "resultsPerPage": 2000, "startIndex": inicio})
        d = _get(f"{NVD_URL}?{q}")
        total = d["totalResults"]
        pagina = d["vulnerabilities"]
        if not pagina:
            break
        filas.extend(v["cve"] for v in pagina)
        inicio += len(pagina)
        print(f"  NVD {inicio}/{total}", file=sys.stderr, flush=True)
        time.sleep(pausa)
    return filas, total


def descargar_epss(ids: list[str], lote: int = 100) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for i in range(0, len(ids), lote):
        q = urllib.parse.urlencode({"cve": ",".join(ids[i:i + lote]), "limit": lote})
        for f in _get(f"{EPSS_URL}?{q}")["data"]:
            out[f["cve"]] = f
        if i % 2000 == 0:
            print(f"  EPSS {i}/{len(ids)}", file=sys.stderr, flush=True)
        time.sleep(0.2)
    return out


def _cvss(metricas: dict) -> tuple[str, str, str, str]:
    """Prefiere v4.0 y luego v3.1; dentro de cada versión, la métrica Primary."""
    for clave in ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
        lista = metricas.get(clave) or []
        if lista:
            m = sorted(lista, key=lambda x: x.get("type") != "Primary")[0]
            d = m["cvssData"]
            return (d.get("version", ""), str(d.get("baseScore", "")),
                    d.get("baseSeverity") or m.get("baseSeverity", ""), m.get("source", ""))
    return "", "", "", ""


def _ssvc(metricas: dict) -> str:
    for m in metricas.get("ssvcV203") or []:
        for o in m.get("ssvcData", {}).get("options", []):
            for k, v in o.items():
                if k.lower() == "exploitation":
                    return str(v).lower()
    return ""


def _afectado(cve: dict) -> tuple[str, str]:
    for bloque in cve.get("affected") or []:
        for a in bloque.get("affectedData") or []:
            fab = a.get("vendor") or ""
            prod = a.get("product") or a.get("packageName") or ""
            if fab or prod:
                return fab[:60], prod[:80]
    return "", ""


def aplanar(cve: dict, epss: dict, kev: dict) -> dict:
    cid = cve["id"]
    met = cve.get("metrics") or {}
    ver, punt, sev, fuente = _cvss(met)
    cwes = sorted({d["value"] for w in cve.get("weaknesses") or [] for d in w.get("description", [])
                   if re.fullmatch(r"CWE-\d+", d["value"])}, key=lambda x: int(x[4:]))
    fab, prod = _afectado(cve)
    refs = cve.get("references") or []
    e = epss.get(cid, {})
    return {
        "cve": cid, "publicado": cve.get("published", "")[:10], "modificado": cve.get("lastModified", "")[:10],
        "estado_nvd": cve.get("vulnStatus", ""),
        "etiquetas": ";".join(sorted({t for x in cve.get("cveTags") or [] for t in x.get("tags", [])})),
        "cna": cve.get("sourceIdentifier", ""), "cwe": ";".join(cwes), "cvss_version": ver, "cvss": punt,
        "severidad": sev.upper(), "cvss_fuente": fuente, "ssvc_explotacion": _ssvc(met),
        "fabricante": fab, "producto": prod,
        "epss": e.get("epss", ""), "epss_percentil": e.get("percentile", ""),
        "kev_fecha": kev.get(cid, ""), "referencia": refs[0]["url"] if refs else "",
    }


def guardar_csv(ruta: Path, filas: list[dict]) -> None:
    """CSV comprimido determinista (sin nombre ni marca de tiempo en la cabecera gzip)."""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNAS, lineterminator="\n")
    w.writeheader()
    for f in sorted(filas, key=lambda x: x["cve"]):
        w.writerow({k: re.sub(r"\s+", " ", str(v)).strip() for k, v in f.items()})
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "wb") as fh, gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0) as gz:
        gz.write(buf.getvalue().encode("utf-8"))


def leer_csv(ruta: Path) -> list[dict]:
    with gzip.open(ruta, "rt", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def resumir(filas: list[dict], mes: str) -> dict:
    rech = [f for f in filas if f["estado_nvd"] == "Rejected"]
    vivos = [f for f in filas if f["estado_nvd"] != "Rejected"]

    def cuenta(campo: str) -> dict:
        c = Counter(f[campo] or "(sin dato)" for f in vivos)
        return dict(sorted(c.items(), key=lambda x: (-x[1], x[0])))

    cwe = Counter(c for f in vivos for c in f["cwe"].split(";") if c)
    epss = [float(f["epss"]) for f in vivos if f["epss"]]
    return {
        "mes": mes,
        "registros_devueltos": len(filas),
        "rechazados": len(rech),
        "publicados_vigentes": len(vivos),
        "disputados": sum("disputed" in f["etiquetas"] for f in vivos),
        "por_anio_del_identificador": dict(sorted(Counter(f["cve"][4:8] for f in vivos).items())),
        "por_estado_nvd": cuenta("estado_nvd"),
        "por_severidad": cuenta("severidad"),
        "por_version_cvss": cuenta("cvss_version"),
        "sin_cwe": sum(not f["cwe"] for f in vivos),
        "cwe_mas_frecuentes": dict(sorted(cwe.items(), key=lambda x: (-x[1], x[0]))[:25]),
        "ssvc_explotacion": cuenta("ssvc_explotacion"),
        "epss": {"con_dato": len(epss), "mayor_o_igual_0_1": sum(e >= 0.1 for e in epss),
                 "mayor_o_igual_0_5": sum(e >= 0.5 for e in epss)},
        "publicados_en_el_mes_y_en_kev": sum(bool(f["kev_fecha"]) for f in vivos),
        "publicados_en_el_mes_e_incorporados_a_kev_en_el_mes": sum(f["kev_fecha"].startswith(mes) for f in vivos),
    }


def adquirir(mes: str) -> int:
    kev_doc = _get(KEV_URL)
    kev = {v["cveID"]: v["dateAdded"] for v in kev_doc["vulnerabilities"]}
    cves, total = descargar_nvd(mes)
    if len(cves) != total:
        print(f"ADVERTENCIA: {len(cves)} descargados frente a totalResults={total}", file=sys.stderr)
    epss = descargar_epss([c["id"] for c in cves])
    d = carpeta(mes)
    guardar_csv(d / "inventario.csv.gz", [aplanar(c, epss, kev) for c in cves])
    res = resumir(leer_csv(d / "inventario.csv.gz"), mes)
    res["consulta"] = {
        "fecha_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "nvd": NVD_URL, "nvd_total_results": total, "criterio_de_fecha": "campo published de NVD, en UTC",
        "kev_version": kev_doc.get("catalogVersion"),
        "epss_fecha": next((e["date"] for e in epss.values()), ""),
    }
    texto = json.dumps(res, ensure_ascii=False, indent=1) + "\n"
    (d / "estadisticas.json").write_text(texto, encoding="utf-8", newline="\n")
    print(f"{len(cves)} registros -> {d}")
    return 0


def clases_por_numero() -> dict[int, Path]:
    out = {}
    for readme in RAIZ.glob("classes/parte-*/*/README.md"):
        m = re.match(r"(\d{3})-", readme.parent.name)
        if m:
            out[int(m.group(1))] = readme
    return out


def verificar(mes: str) -> list[str]:
    d = carpeta(mes)
    filas = leer_csv(d / "inventario.csv.gz")
    res = json.loads((d / "estadisticas.json").read_text(encoding="utf-8"))
    err = [f"duplicado: {i}" for i, n in Counter(f["cve"] for f in filas).items() if n > 1]
    err += [f"identificador mal formado: {f['cve']}" for f in filas
            if not re.fullmatch(r"CVE-\d{4}-\d{4,}", f["cve"])]
    err += [f"fuera del mes: {f['cve']} {f['publicado']}" for f in filas if not f["publicado"].startswith(mes)]
    err += [f"estadística desfasada: {k}" for k, v in resumir(filas, mes).items() if res.get(k) != v]
    mapa = d / "mapa-curricular.json"
    if mapa.exists():
        clases = clases_por_numero()
        inst = d / "instantanea.json"
        en_inst = ({c["cve"] for c in json.loads(inst.read_text(encoding="utf-8"))["cves"]}
                   if inst.exists() else set())
        for c in json.loads(mapa.read_text(encoding="utf-8"))["casos"]:
            if c["cve"] not in en_inst:
                err.append(f"{c['cve']}: en el mapa pero no en la instantánea")
            for n in [c["clase_canonica"], *c.get("clases_relacionadas", [])]:
                if n not in clases:
                    err.append(f"{c['cve']}: clase {n} inexistente")
                elif n == c["clase_canonica"] and c["cve"] not in clases[n].read_text(encoding="utf-8"):
                    err.append(f"{c['cve']}: la clase canónica {n} no lo cita")
            lab = c.get("laboratorio", "").split("::")[0]
            if lab and not (RAIZ / lab).exists():
                err.append(f"{c['cve']}: laboratorio inexistente {lab}")
    return err


def leer_volcado(ruta: Path):
    """Recorre un volcado ``*_all_CVEs_at_midnight.zip`` y entrega (id, estado, fecha).

    El ZIP publicado contiene otro ``cves.zip``: se extrae una vez junto al original.
    """
    with zipfile.ZipFile(ruta) as externo:
        interno = ruta
        if externo.namelist() == ["cves.zip"]:
            # El nombre extraído depende del volcado: así otro volcado no reutiliza el anterior.
            interno = ruta.with_name(f"{ruta.stem}-{externo.getinfo('cves.zip').CRC:08x}-cves.zip")
            if not interno.exists():
                parcial = interno.with_suffix(".parcial")
                with externo.open("cves.zip") as origen, open(parcial, "wb") as destino:
                    shutil.copyfileobj(origen, destino, 1 << 20)
                parcial.replace(interno)
    with zipfile.ZipFile(interno) as z:
        for nombre in z.namelist():
            base = nombre.rsplit("/", 1)[-1]
            if not (base.startswith("CVE-") and base.endswith(".json")):
                continue
            meta = json.loads(z.read(nombre)).get("cveMetadata", {})
            yield meta.get("cveId", base[:-5]), meta.get("state", ""), (meta.get("datePublished") or "")[:10]


def cruzar(filas: list[dict], registros, mes: str) -> tuple[dict, list[dict]]:
    """Cruza el inventario NVD del mes con los registros oficiales.

    ``registros`` es un iterable de (id, estado, fecha_publicacion).
    """
    nvd = {f["cve"]: f for f in filas}
    oficiales: dict[str, tuple[str, str]] = {}
    del_mes: set[str] = set()
    total = 0
    for cid, estado, fecha in registros:
        total += 1
        if fecha.startswith(mes) and estado == "PUBLISHED":
            del_mes.add(cid)
        if cid in nvd or fecha.startswith(mes):
            oficiales[cid] = (estado, fecha)
    vigentes = {c for c, f in nvd.items() if f["estado_nvd"] != "Rejected"}
    difs = []
    for cid in sorted(vigentes - del_mes):
        estado, fecha = oficiales.get(cid, ("(no está en el volcado)", ""))
        motivo = ("rechazado-en-registro" if estado == "REJECTED" else
                  "ausente-del-volcado" if not fecha else "fecha-cna-fuera-del-mes")
        difs.append({"cve": cid, "fecha_nvd": nvd[cid]["publicado"], "fecha_cna": fecha,
                     "estado_cna": estado, "motivo": motivo})
    for cid in sorted(del_mes - vigentes):
        difs.append({"cve": cid, "fecha_nvd": nvd.get(cid, {}).get("publicado", ""), "fecha_cna": oficiales[cid][1],
                     "estado_cna": "PUBLISHED",
                     "motivo": "rechazado-en-nvd" if cid in nvd else "nvd-lo-fecha-fuera-del-mes"})
    comunes = vigentes & del_mes
    resumen = {
        "mes": mes,
        "registros_en_el_volcado": total,
        "publicados_en_el_mes_segun_registro": len(del_mes),
        "publicados_en_el_mes_segun_nvd": len(vigentes),
        "en_ambos": len(comunes),
        "mismo_dia": sum(nvd[c]["publicado"] == oficiales[c][1] for c in comunes),
        "por_motivo": dict(sorted(Counter(d["motivo"] for d in difs).items())),
    }
    return resumen, difs


def contrastar(mes: str, volcado: Path) -> int:
    d = carpeta(mes)
    resumen, difs = cruzar(leer_csv(d / "inventario.csv.gz"), leer_volcado(volcado), mes)
    huella = hashlib.sha256()
    with open(volcado, "rb") as fh:
        for bloque in iter(lambda: fh.read(1 << 20), b""):
            huella.update(bloque)
    resumen["volcado"] = {"archivo": volcado.name, "bytes": volcado.stat().st_size, "sha256": huella.hexdigest(),
                          "origen": "https://github.com/CVEProject/cvelistV5/releases",
                          "nota": "se conserva solo en local; no se versiona"}
    (d / "contraste-cvelist.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1) + "\n",
                                              encoding="utf-8", newline="\n")
    campos = ["cve", "fecha_nvd", "fecha_cna", "estado_cna", "motivo"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=campos, lineterminator="\n")
    w.writeheader()
    w.writerows(difs)
    with open(d / "contraste-diferencias.csv.gz", "wb") as fh, gzip.GzipFile(filename="", mode="wb", fileobj=fh,
                                                                              mtime=0) as gz:
        gz.write(buf.getvalue().encode("utf-8"))
    print(json.dumps(resumen, ensure_ascii=False, indent=1))
    return 0


def cobertura(mes: str) -> str:
    """Matriz CVE → clases que ya lo citan; propone clases por CWE para los no citados."""
    clases = clases_por_numero()
    textos = {n: p.read_text(encoding="utf-8") for n, p in clases.items()}
    cwe_mapa = json.loads((RAIZ / "knowledge/cwe/pedagogico/mapa-curricular.json").read_text(encoding="utf-8"))
    inst = json.loads((carpeta(mes) / "instantanea.json").read_text(encoding="utf-8"))
    lineas = ["| CVE | CWE | Clases que lo citan | Propuesta por CWE si no se cita |", "|---|---|---|---|"]
    for c in inst["cves"]:
        cid = c["cve"]
        citan = sorted(n for n, t in textos.items() if cid in t)
        cwes = c["registro"].get("cwe_registro") or c.get("kev", {}).get("cwe_kev", [])
        prop = sorted({n for w in cwes for n in cwe_mapa["entradas"].get(w, {}).get("teoria", [])})
        lineas.append(f"| `{cid}` | {', '.join(cwes) or '—'} | {', '.join(map(str, citan)) or '—'} | "
                      f"{', '.join(map(str, prop)) if not citan and prop else '—'} |")
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("orden", choices=["adquirir", "estadisticas", "verificar", "cobertura", "contrastar"])
    p.add_argument("--mes", required=True, help="AAAA-MM")
    p.add_argument("--volcado", type=Path, help="ZIP de cvelistV5 (solo para contrastar)")
    a = p.parse_args(argv)
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", a.mes):
        p.error("--mes debe ser AAAA-MM")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if a.orden == "adquirir":
        return adquirir(a.mes)
    if a.orden == "estadisticas":
        filas = leer_csv(carpeta(a.mes) / "inventario.csv.gz")
        print(json.dumps(resumir(filas, a.mes), ensure_ascii=False, indent=1))
        return 0
    if a.orden == "contrastar":
        if not a.volcado or not a.volcado.is_file():
            p.error("contrastar necesita --volcado con un archivo existente")
        return contrastar(a.mes, a.volcado)
    if a.orden == "cobertura":
        print(cobertura(a.mes))
        return 0
    err = verificar(a.mes)
    print("\n".join(err) if err else f"inventario {a.mes}: íntegro")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
