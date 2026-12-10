#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Consultar y mantener la base local de MITRE ATLAS sin servicios externos.

Consulta (sin red, solo biblioteca estándar):

    python scripts/atlas_kb.py estado
    python scripts/atlas_kb.py mostrar AML.T0051
    python scripts/atlas_kb.py buscar "inyección de prompts"
    python scripts/atlas_kb.py mitigaciones AML.T0051
    python scripts/atlas_kb.py casos AML.T0051
    python scripts/atlas_kb.py clases AML.T0051

Mantenimiento:

    python scripts/atlas_kb.py publicaciones                   # (red) versiones oficiales
    python scripts/atlas_kb.py comprobar --salida informe.md   # (red) ¿hay una más nueva?
    python scripts/atlas_kb.py importar --descargar            # (red) requiere PyYAML
    python scripts/atlas_kb.py importar --archivo ATLAS.yaml --changelog CHANGELOG.md
    python scripts/atlas_kb.py verificar                       # huellas, relaciones y citas
    python scripts/atlas_kb.py cobertura --escribir | --check

La importación nunca toca `pedagogico/` ni las clases: los cambios quedan en el
árbol de trabajo para que una persona los revise antes de confirmarlos.
Código de salida 0 = correcto, 1 = hay errores.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import atlas_lib as L  # noqa: E402

REPO = "mitre-atlas/atlas-data"
API = f"https://api.github.com/repos/{REPO}"
CRUDO = f"https://raw.githubusercontent.com/{REPO}"
AGENTE = "atlas-kb-educativo"  # nombre genérico: sin datos de contacto
MATRIZ = L.RAIZ / "docs" / "matriz-cobertura-atlas.md"
ETIQUETA = re.compile(r"v\d{4}\.\d{2}(?:\.\d+)?")

# Secciones de una clase que cuentan como explicación y como práctica.
SECCION_EXPLICA = ("🧠",)
SECCION_PRACTICA = ("🧪", "✍️", "📝")


# --------------------------------------------------------------------------
# Red
# --------------------------------------------------------------------------
def _descargar(url: str, limite: int = 20_000_000) -> bytes:
    peticion = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    # Las URL se construyen con constantes https y una etiqueta validada con ETIQUETA.
    with urllib.request.urlopen(peticion, timeout=60) as respuesta:  # nosec B310
        datos = respuesta.read(limite + 1)
        esperado = respuesta.headers.get("Content-Length")
    if len(datos) > limite:
        raise L.ErrorATLAS(f"descarga mayor que el límite de {limite} bytes: {url}")
    if esperado and respuesta.headers.get("Content-Encoding") is None and len(datos) != int(esperado):
        raise L.ErrorATLAS(f"descarga incompleta ({len(datos)} de {esperado} bytes): {url}")
    return datos


def _publicaciones() -> list[dict]:
    lista = json.loads(_descargar(f"{API}/releases?per_page=30"))
    return [{"etiqueta": r["tag_name"], "fecha": r["published_at"][:10]}
            for r in lista
            if not r["draft"] and not r["prerelease"] and ETIQUETA.fullmatch(r["tag_name"])]


def _clave_version(texto: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", texto))


def _commit_de(etiqueta: str) -> str:
    return json.loads(_descargar(f"{API}/commits/{etiqueta}"))["sha"]


def _yaml_a_base(crudo: bytes) -> dict:
    try:
        import yaml
    except ImportError:
        raise L.ErrorATLAS("la importación requiere PyYAML: python -m pip install pyyaml==6.0.3") from None
    try:
        doc = yaml.safe_load(crudo.decode("utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError) as exc:
        raise L.ErrorATLAS(f"YAML inválido: {exc}") from None
    return L.normalizar(doc)


# --------------------------------------------------------------------------
# Clases y laboratorios
# --------------------------------------------------------------------------
def _clases() -> list[Path]:
    return sorted(L.RAIZ.glob("classes/parte-*/[0-9][0-9][0-9]-*/README.md"),
                  key=lambda p: p.parent.name)


def citas_por_clase() -> dict[str, dict[str, set[str]]]:
    """{id: {"citan": {rutas}, "explican": {...}, "practican": {...}}}."""
    salida: dict[str, dict[str, set[str]]] = {}
    for ruta in _clases():
        rel = ruta.relative_to(L.RAIZ).as_posix()
        seccion = ""
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            if linea.startswith("## "):
                seccion = linea[3:].strip()
            for ident in L.ID_EN_TEXTO.findall(linea):
                reg = salida.setdefault(ident, {"citan": set(), "explican": set(), "practican": set()})
                reg["citan"].add(rel)
                if seccion.startswith(SECCION_EXPLICA):
                    reg["explican"].add(rel)
                if seccion.startswith(SECCION_PRACTICA):
                    reg["practican"].add(rel)
    return salida


def declaraciones_de_laboratorio() -> list[tuple[str, dict]]:
    return [(p.parent.name, json.loads(p.read_text(encoding="utf-8")))
            for p in sorted(L.RAIZ.glob("labs/*/cobertura-atlas.json"))]


def referencias_invalidas(base: L.BaseATLAS) -> list[str]:
    """Identificadores citados en el repositorio que no existen en la instantánea.

    Se excluye lo que por definición habla de versiones anteriores: la propia base,
    el informe de integración y los bloques de historial.
    """
    excluir = ("knowledge/mitre-atlas/", "docs/auditoria-integracion-atlas.md")
    errores = []
    patrones = ("classes/**/*.md", "labs/**/*.md", "labs/**/*.json", "labs/**/*.py",
                "docs/**/*.md", "rutas/*.md", "autoevaluaciones/preguntas.json", "*.md")
    for patron in patrones:
        for ruta in sorted(L.RAIZ.glob(patron)):
            rel = ruta.relative_to(L.RAIZ).as_posix()
            # Las pruebas usan identificadores inventados a propósito.
            if rel.startswith(excluir) or "/tests/" in rel or not ruta.is_file():
                continue
            for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
                for ident in L.ID_EN_TEXTO.findall(linea):
                    if not base.existe(ident):
                        errores.append(f"{rel}:{n}: {ident} no existe en ATLAS {base.version}")
    return errores


def errores_pedagogicos(base: L.BaseATLAS) -> list[str]:
    errores = []
    for ident in L.cargar_pedagogico("traducciones-es.json").get("nombres", {}):
        if not base.existe(ident):
            errores.append(f"traducciones-es.json: {ident} ya no existe")
    for i, rel in enumerate(L.cargar_pedagogico("relaciones-marcos.json").get("relaciones", [])):
        faltan = {"atlas", "marco", "destino", "confianza", "justificacion"} - set(rel)
        if faltan:
            errores.append(f"relaciones-marcos.json[{i}]: faltan campos {sorted(faltan)}")
        elif not base.existe(rel["atlas"]):
            errores.append(f"relaciones-marcos.json[{i}]: {rel['atlas']} no existe")
        elif rel["confianza"] not in ("alta", "media", "baja"):
            errores.append(f"relaciones-marcos.json[{i}]: confianza no válida")
    for laboratorio, decl in declaraciones_de_laboratorio():
        for campo in ("tecnicas", "mitigaciones"):
            for ident in decl.get(campo, {}):
                if not base.existe(ident):
                    errores.append(f"labs/{laboratorio}: {ident} no existe")
    return errores


# --------------------------------------------------------------------------
# Cobertura
# --------------------------------------------------------------------------
def _pct(parte: int, total: int) -> str:
    return f"{parte} de {total} ({100 * parte / total:.1f} %)" if total else "0 de 0"


def matriz_cobertura(base: L.BaseATLAS) -> str:
    datos = base.datos
    citas = citas_por_clase()
    labs = declaraciones_de_laboratorio()
    nombres = L.cargar_pedagogico("traducciones-es.json").get("nombres", {})
    tecnicas, mitigaciones, casos = datos["tecnicas"], datos["mitigaciones"], datos["casos"]

    def con(coleccion: dict, clave: str) -> set[str]:
        return {i for i in coleccion if citas.get(i, {}).get(clave)}

    lab_tec = {i for _, d in labs for i in d.get("tecnicas", {})}
    lab_mit = {i for _, d in labs for i in d.get("mitigaciones", {})}
    relaciones = L.cargar_pedagogico("relaciones-marcos.json").get("relaciones", [])
    oficiales_attack = sum(1 for c in ("tacticas", "tecnicas", "mitigaciones")
                           for r in datos[c].values() if r.get("attack"))

    s = ["# Matriz de cobertura de MITRE ATLAS", "",
         "> Generada por `python scripts/atlas_kb.py cobertura --escribir`. No se edita a mano.",
         f"> Instantánea: ATLAS **{base.version}** publicada el {datos['fecha_publicacion']}.", "",
         "## Qué mide cada columna", "",
         "| Métrica | Fórmula | Qué **no** demuestra |", "|---|---|---|",
         "| Referenciada | técnicas cuyo ID aparece en alguna clase ÷ técnicas totales | que se explique |",
         "| Explicada | ID dentro de la sección «Explicación en profundidad» ÷ total | que el alumno la domine |",
         "| Con práctica | ID dentro de laboratorio guiado, ejercicios o reto ÷ total | que exista código |",
         "| Con laboratorio probado | ID declarado en `labs/*/cobertura-atlas.json` con prueba "
         "automatizada ÷ total | eficacia en producción |", "",
         "Los denominadores incluyen técnicas y subtécnicas. La presencia de un identificador es "
         "una aproximación a la cobertura curricular, no una medida de calidad. Una técnica "
         "explicada no implica una detección implementada, y una detección probada con datos "
         "sintéticos no protege por sí sola un entorno real.", "",
         "## Resumen", "", "| Objeto | Referenciado | Explicado | Con práctica | Con laboratorio probado |",
         "|---|---|---|---|---|"]
    for etiqueta, col, lab in (("Técnicas y subtécnicas", tecnicas, lab_tec),
                               ("Mitigaciones", mitigaciones, lab_mit),
                               ("Casos de estudio", casos, set())):
        n = len(col)
        s.append(f"| {etiqueta} | {_pct(len(con(col, 'citan')), n)} | "
                 f"{_pct(len(con(col, 'explican')), n)} | {_pct(len(con(col, 'practican')), n)} | "
                 f"{_pct(len(lab), n) if col is not casos else 'no aplica'} |")
    s += ["", "## Por táctica", "",
          "Una técnica asociada a varias tácticas cuenta en cada una.", "",
          "| Táctica | Técnicas | Referenciadas | Explicadas | Con laboratorio |",
          "|---|---:|---:|---:|---:|"]
    indice = L.indices(datos)["por_tactica"]
    for tac in datos["orden_tacticas"]:
        ids = indice[tac]
        s.append(f"| {tac} {nombres.get(tac) or datos['tacticas'][tac]['nombre']} | {len(ids)} | "
                 f"{sum(1 for i in ids if citas.get(i, {}).get('citan'))} | "
                 f"{sum(1 for i in ids if citas.get(i, {}).get('explican'))} | "
                 f"{sum(1 for i in ids if i in lab_tec)} |")
    s += ["", "## Laboratorios y su evidencia", ""]
    for nombre, decl in labs:
        s += [f"### `labs/{nombre}`", "", "| ID | Prueba que lo ejercita |", "|---|---|"]
        for campo in ("tecnicas", "mitigaciones"):
            s += [f"| {i} {nombres.get(i, '')} | `{p}` |" for i, p in sorted(decl.get(campo, {}).items())]
        s.append("")
    s += ["## Relaciones con otros marcos", "",
          f"- Referencias a ATT&CK **oficiales** (campo `attack-reference` de MITRE): {oficiales_attack}.",
          f"- Relaciones **educativas** del programa (`pedagogico/relaciones-marcos.json`): {len(relaciones)}.",
          "", "## Brechas", "",
          "Técnicas de primer nivel sin ninguna referencia en las clases:", ""]
    brecha = sorted(i for i, t in tecnicas.items() if not t["padre"] and not citas.get(i, {}).get("citan"))
    s += [f"- {i} — {nombres.get(i) or tecnicas[i]['nombre']}" for i in brecha] or ["- Ninguna."]
    return "\n".join(s) + "\n"


# --------------------------------------------------------------------------
# Órdenes
# --------------------------------------------------------------------------
def _cargar() -> L.BaseATLAS:
    try:
        return L.BaseATLAS.cargar()
    except FileNotFoundError as exc:
        raise SystemExit(f"ERROR: {exc}")


def _obtener(base: L.BaseATLAS, ident: str) -> dict:
    try:
        return base.obtener(ident)
    except (ValueError, KeyError) as exc:
        raise SystemExit(f"ERROR: {exc.args[0]}")


def _traducciones() -> dict:
    return L.cargar_pedagogico("traducciones-es.json").get("nombres", {})


def _linea(base: L.BaseATLAS, ident: str) -> str:
    reg = base.obtener(ident)
    es = _traducciones().get(ident)
    return f"{ident}  {reg['nombre']}" + (f"  [es: {es}]" if es else "")


def cmd_estado(_args) -> int:
    base = _cargar()
    fecha = dt.date.fromisoformat(base.datos["fecha_publicacion"])
    print(f"ATLAS {base.version} · publicada {fecha} · formato {base.datos['formato']}")
    print(f"Antigüedad de la publicación: {(dt.date.today() - fecha).days} días")
    for nombre, n in base.procedencia.get("conteos", {}).items():
        print(f"  {nombre:13} {n}")
    return 0


def cmd_mostrar(args) -> int:
    base = _cargar()
    reg = _obtener(base, args.id)
    ident = reg["id"]
    print(_linea(base, ident))
    print(L.url_de(ident))
    print(f"Modificado: {reg['modificado']}")
    if reg.get("madurez"):
        print(f"Madurez: {reg['madurez']} · Plataformas: {', '.join(reg['plataformas'])}")
    for titulo, campo in (("Tácticas", "tacticas"), ("Subtécnicas", "subtecnicas")):
        if reg.get(campo):
            print(f"{titulo}:")
            for otro in reg[campo]:
                print(f"  {_linea(base, otro)}")
    if reg.get("padre"):
        print(f"Técnica padre: {_linea(base, reg['padre'])}")
    if reg.get("attack"):
        print(f"ATT&CK (relación oficial): {reg['attack']['id']} {reg['attack']['url']}")
    print("\n" + reg["descripcion"])
    for paso in reg.get("pasos", []):
        print(f"\n[{paso['paso']}] {_linea(base, paso['tecnica'])} ({paso['tactica']})")
        print(f"    {paso['descripcion']}")
    return 0


def cmd_buscar(args) -> int:
    base = _cargar()
    hallados = base.buscar(" ".join(args.texto), _traducciones())
    for reg in hallados[: args.limite]:
        print(_linea(base, reg["id"]))
    print(f"-- {len(hallados)} resultado(s) en ATLAS {base.version}")
    return 0 if hallados else 1


def cmd_mitigaciones(args) -> int:
    base = _cargar()
    reg = _obtener(base, args.id)
    if "mitigaciones" not in reg:
        raise SystemExit("ERROR: indique una técnica (AML.T####)")
    ids = list(reg["mitigaciones"])
    if not ids and reg.get("padre"):
        print(f"{reg['id']} no tiene mitigaciones propias; las de su técnica padre {reg['padre']}:")
        ids = base.obtener(reg["padre"])["mitigaciones"]
    for ident in ids:
        print(_linea(base, ident))
        for t in base.obtener(ident)["tecnicas"]:
            if t["id"] in (reg["id"], reg.get("padre")) and t["uso"]:
                print(f"    {t['uso']}")
    if not ids:
        print("ATLAS no asocia ninguna mitigación a esta técnica.")
    return 0


def cmd_casos(args) -> int:
    base = _cargar()
    reg = _obtener(base, args.id)
    for ident in reg.get("casos", []):
        caso = base.obtener(ident)
        print(f"{ident}  [{caso['tipo']}] {caso['inicio']}  {caso['nombre']}")
    print(f"-- {len(reg.get('casos', []))} caso(s)")
    return 0


def cmd_clases(args) -> int:
    base = _cargar()
    ident = _obtener(base, args.id)["id"]
    citas = citas_por_clase().get(ident)
    if not citas:
        print(f"{ident}: ninguna clase lo cita todavía.")
        return 0
    for ruta in sorted(citas["citan"]):
        marcas = [m for m, c in (("explica", "explican"), ("practica", "practican")) if ruta in citas[c]]
        print(f"{ruta}  {', '.join(marcas)}")
    for laboratorio, decl in declaraciones_de_laboratorio():
        if ident in decl.get("tecnicas", {}) or ident in decl.get("mitigaciones", {}):
            print(f"labs/{laboratorio}  prueba automatizada")
    return 0


def cmd_publicaciones(_args) -> int:
    local = L.BaseATLAS.cargar().version if (L.INSTANTANEA / "atlas.json").is_file() else None
    for p in _publicaciones():
        marca = "  <- local" if p["etiqueta"].lstrip("v") == local else ""
        print(f"{p['etiqueta']}  {p['fecha']}{marca}")
    return 0


def _informe_diferencias(dif: dict) -> str:
    s = [f"# Cambios de ATLAS {dif['desde']} a {dif['hasta']}", "",
         "> Generado por `python scripts/atlas_kb.py`. Requiere revisión humana antes de integrarse.", ""]
    for coleccion in L.COLECCIONES:
        d = dif[coleccion]
        if not any(d.values()):
            continue
        s += [f"## {coleccion.capitalize()}", "",
              f"Nuevos: {len(d['nuevos'])} · retirados: {len(d['retirados'])} · "
              f"renombrados: {len(d['renombrados'])} · modificados: {len(d['modificados'])} · "
              f"con relaciones cambiadas: {len(d['relaciones'])}.", ""]
        for titulo, campo in (("Nuevos", "nuevos"), ("Retirados", "retirados")):
            if d[campo]:
                s += [f"### {titulo} ({coleccion})", ""] + [f"- {i} — {n}" for i, n in d[campo]] + [""]
        if d["renombrados"]:
            s += [f"### Renombrados ({coleccion})", ""]
            s += [f"- {i}: «{a}» → «{b}»" for i, a, b in d["renombrados"]] + [""]
        if d["relaciones"]:
            s += [f"### Relaciones cambiadas ({coleccion})", ""]
            s += [f"- {i}: {', '.join(campos)}" for i, campos in d["relaciones"]] + [""]
    return "\n".join(s).rstrip() + "\n"


def cmd_comprobar(args) -> int:
    base = _cargar()
    try:
        ultima = max(_publicaciones(), key=lambda p: _clave_version(p["etiqueta"]))
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"Sin acceso a las publicaciones ({exc}); sigue vigente la instantánea local {base.version}.")
        return 0
    if _clave_version(ultima["etiqueta"]) <= _clave_version(base.version):
        print(f"La instantánea local {base.version} es la publicación estable más reciente.")
        return 0
    print(f"NOVEDAD: {ultima['etiqueta']} ({ultima['fecha']}) frente a la local {base.version}.")
    if args.salida:
        crudo = _descargar(f"{CRUDO}/{ultima['etiqueta']}/dist/v6/ATLAS-{ultima['etiqueta'][1:]}.yaml")
        dif = L.diferencias(base.datos, _yaml_a_base(crudo))
        Path(args.salida).write_text(_informe_diferencias(dif), encoding="utf-8", newline="\n")
        print(f"Informe de diferencias: {args.salida}")
    return 2 if args.fallar_si_hay_novedad else 0


def cmd_importar(args) -> int:
    anterior = L.BaseATLAS.cargar() if (L.INSTANTANEA / "atlas.json").is_file() else None
    procedencia = {"consultado": dt.date.today().isoformat(), "repositorio": f"https://github.com/{REPO}",
                   "licencia": "Apache-2.0 (ver LICENCIA-ATLAS.md)"}
    changelog = ""
    if args.descargar:
        etiqueta = args.version or max(_publicaciones(),
                                       key=lambda p: _clave_version(p["etiqueta"]))["etiqueta"]
        if not ETIQUETA.fullmatch(etiqueta):
            raise L.ErrorATLAS(f"etiqueta no válida: {etiqueta}")
        url = f"{CRUDO}/{etiqueta}/dist/v6/ATLAS-{etiqueta[1:]}.yaml"
        crudo = _descargar(url)
        changelog = _descargar(f"{CRUDO}/{etiqueta}/CHANGELOG.md").decode("utf-8")
        procedencia.update(url=url, etiqueta=etiqueta, commit=_commit_de(etiqueta))
    else:
        crudo = Path(args.archivo).read_bytes()
        if args.changelog:
            changelog = Path(args.changelog).read_text(encoding="utf-8")
        procedencia.update(url="(fichero local)", etiqueta="", commit="")

    nueva = _yaml_a_base(crudo)
    if anterior and anterior.procedencia.get("sha256_yaml") == L.sha256(crudo):
        print(f"Sin cambios: ATLAS {nueva['version']} ya está importada.")
        return 0
    if anterior and _clave_version(nueva["version"]) < _clave_version(anterior.version) and not args.forzar:
        raise L.ErrorATLAS(f"{nueva['version']} es anterior a la local {anterior.version}; use --forzar")

    dif = L.diferencias(anterior.datos, nueva) if anterior else None
    L.escribir_instantanea(crudo, nueva, procedencia)
    print(f"Importada ATLAS {nueva['version']}: {L.conteos(nueva)}")
    if dif and dif["desde"] != dif["hasta"]:
        registrar_historial(dif, changelog)
    return 0


def registrar_historial(dif: dict, changelog: str) -> None:
    L.HISTORIAL.mkdir(parents=True, exist_ok=True)
    nombre = f"cambios-{dif['desde']}-a-{dif['hasta']}.md"
    (L.HISTORIAL / nombre).write_text(_informe_diferencias(dif), encoding="utf-8", newline="\n")
    retirados = {i for i, _ in dif["tecnicas"]["retirados"]}
    ruta = L.HISTORIAL / "retirados.json"
    historico = json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else {"retirados": {}}
    mapa = L.reemplazos_del_changelog(changelog, retirados)
    for ident, nombre_antiguo in dif["tecnicas"]["retirados"]:
        historico["retirados"][ident] = {
            "nombre": nombre_antiguo, "retirado_entre": [dif["desde"], dif["hasta"]],
            **mapa.get(ident, {"reemplazo": None, "version": None,
                               "evidencia": "el CHANGELOG oficial no declara reemplazo"})}
    ruta.write_bytes(L.volcar_json(historico))
    print(f"Historial: knowledge/mitre-atlas/historial/{nombre}")


def cmd_diff(args) -> int:
    dif = L.diferencias(_yaml_a_base(Path(args.anterior).read_bytes()),
                        _yaml_a_base(Path(args.nueva).read_bytes()))
    print(_informe_diferencias(dif))
    return 0


def errores_de_instantanea() -> list[str]:
    errores = L.verificar_huellas()
    if errores:
        return errores
    base = L.BaseATLAS.cargar()
    errores = L.validar(base.datos)
    guardados = json.loads((L.INSTANTANEA / "indices.json").read_text(encoding="utf-8"))
    if guardados != L.indices(base.datos):
        errores.append("indices.json no corresponde a atlas.json")
    return errores


def cmd_verificar(args) -> int:
    errores = errores_de_instantanea()
    if not errores:
        base = _cargar()
        if args.reconstruir:
            crudo = gzip.decompress((L.INSTANTANEA / "ATLAS.yaml.gz").read_bytes())
            if _yaml_a_base(crudo) != base.datos:
                errores.append("atlas.json no se reproduce a partir del YAML oficial guardado")
        errores += errores_pedagogicos(base) + referencias_invalidas(base)
    for e in errores[:60]:
        print(f"ERROR: {e}")
    if errores:
        print(f"-- {len(errores)} problema(s)")
        return 1
    print(f"OK: instantánea ATLAS {L.BaseATLAS.cargar().version}, relaciones y citas del repositorio.")
    return 0


def cmd_cobertura(args) -> int:
    texto = matriz_cobertura(_cargar())
    if args.escribir:
        MATRIZ.write_text(texto, encoding="utf-8", newline="\n")
        print(f"Escrito {MATRIZ.relative_to(L.RAIZ).as_posix()}")
        return 0
    if args.check:
        actual = MATRIZ.read_text(encoding="utf-8") if MATRIZ.is_file() else ""
        if actual.replace("\r\n", "\n") != texto:
            print("ERROR: la matriz de cobertura ATLAS está desactualizada (cobertura --escribir)")
            return 1
        print("OK: matriz de cobertura ATLAS al día.")
        return 0
    print(texto)
    return 0


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="orden", required=True)
    sub.add_parser("estado").set_defaults(func=cmd_estado)
    for nombre, func in (("mostrar", cmd_mostrar), ("mitigaciones", cmd_mitigaciones),
                         ("casos", cmd_casos), ("clases", cmd_clases)):
        s = sub.add_parser(nombre)
        s.add_argument("id")
        s.set_defaults(func=func)
    s = sub.add_parser("buscar")
    s.add_argument("texto", nargs="+")
    s.add_argument("--limite", type=int, default=25)
    s.set_defaults(func=cmd_buscar)
    sub.add_parser("publicaciones").set_defaults(func=cmd_publicaciones)
    s = sub.add_parser("comprobar")
    s.add_argument("--salida")
    s.add_argument("--fallar-si-hay-novedad", action="store_true")
    s.set_defaults(func=cmd_comprobar)
    s = sub.add_parser("importar")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--descargar", action="store_true")
    g.add_argument("--archivo")
    s.add_argument("--version", help="etiqueta, p. ej. v2026.11")
    s.add_argument("--changelog")
    s.add_argument("--forzar", action="store_true")
    s.set_defaults(func=cmd_importar)
    s = sub.add_parser("diff")
    s.add_argument("anterior")
    s.add_argument("nueva")
    s.set_defaults(func=cmd_diff)
    s = sub.add_parser("verificar")
    s.add_argument("--reconstruir", action="store_true", help="requiere PyYAML")
    s.set_defaults(func=cmd_verificar)
    s = sub.add_parser("cobertura")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--escribir", action="store_true")
    g.add_argument("--check", action="store_true")
    s.set_defaults(func=cmd_cobertura)
    return p


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = construir_parser().parse_args(argv)
    try:
        return args.func(args)
    except L.ErrorATLAS as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"ERROR de red: {exc}. La instantánea local no se ha modificado.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
