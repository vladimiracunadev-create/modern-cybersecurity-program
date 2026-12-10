#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Biblioteca de la base de conocimiento MITRE ATLAS del programa.

La instantánea vigente vive en `knowledge/mitre-atlas/instantanea/` y se compone de:

* `ATLAS.yaml.gz`    — el fichero oficial tal cual (comprimido), la fuente.
* `atlas.json`       — los mismos datos normalizados, legibles sin dependencias.
* `indices.json`     — índices derivados de `atlas.json`.
* `PROCEDENCIA.json` — versión, fecha, URL, commit y huellas.

Solo la importación necesita PyYAML; consultar, validar huellas y relaciones, y
generar el sitio funcionan con la biblioteca estándar y sin red.

La instantánea se sustituye entera mediante un renombrado de directorio: una
descarga incompleta o inválida nunca destruye la base que ya funcionaba.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import shutil
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
KB = RAIZ / "knowledge" / "mitre-atlas"
INSTANTANEA = KB / "instantanea"
PEDAGOGICO = KB / "pedagogico"
HISTORIAL = KB / "historial"

ESQUEMA = 1
FORMATOS_ADMITIDOS = ("6.",)  # prefijos de `format-version` que sabemos leer

SECCIONES = {
    "tactics": ("tacticas", r"AML\.TA\d{4}"),
    "techniques": ("tecnicas", r"AML\.T\d{4}(?:\.\d{3})?"),
    "mitigations": ("mitigaciones", r"AML\.M\d{4}"),
    "case-studies": ("casos", r"AML\.CS\d{4}"),
    "entities": ("entidades", r"AML\.E\d{4}"),
    "software": ("software", r"AML\.S\d{4}"),
}
COLECCIONES = tuple(nombre for nombre, _ in SECCIONES.values())

# Cualquier identificador ATLAS citado en un texto del repositorio.
ID_EN_TEXTO = re.compile(r"\bAML\.(?:TA\d{4}|T\d{4}(?:\.\d{3})?|M\d{4}|CS\d{4}|E\d{4}|S\d{4})\b")


class ErrorATLAS(Exception):
    """Datos oficiales inválidos, incompletos o en un formato desconocido."""


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------
def sha256(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def volcar_json(objeto) -> bytes:
    """Serialización determinista: mismas entradas, mismos bytes."""
    texto = json.dumps(objeto, ensure_ascii=False, sort_keys=True, indent=1)
    return (texto + "\n").encode("utf-8")


def plano(texto: str) -> str:
    """Minúsculas sin tildes, para buscar «inyección» escribiendo «inyeccion»."""
    base = unicodedata.normalize("NFKD", str(texto).casefold())
    return "".join(c for c in base if not unicodedata.combining(c))


def url_de(identificador: str) -> str:
    """URL pública en atlas.mitre.org del objeto identificado."""
    ruta = {"TA": "tactics", "CS": "studies", "T": "techniques",
            "M": "mitigations", "E": "entities", "S": "software"}
    m = re.match(r"AML\.(TA|CS|T|M|E|S)", identificador)
    if not m:
        raise ValueError(f"identificador ATLAS no reconocido: {identificador}")
    return f"https://atlas.mitre.org/{ruta[m.group(1)]}/{identificador}"


# --------------------------------------------------------------------------
# Normalización
# --------------------------------------------------------------------------
def _texto(valor) -> str:
    return "" if valor is None else str(valor)


def _fecha(valor) -> str:
    return _texto(valor)[:10]


def _referencias(lista) -> list[dict]:
    salida = []
    for r in lista or []:
        salida.append({"titulo": _texto(r.get("title")), "url": _texto(r.get("url"))})
    return salida


def _base(obj: dict) -> dict:
    registro = {
        "id": obj["id"],
        "nombre": _texto(obj.get("name")),
        "descripcion": _texto(obj.get("description")).strip(),
        "creado": _fecha(obj.get("created-date")),
        "modificado": _fecha(obj.get("modified-date")),
        "referencias": _referencias(obj.get("references")),
    }
    attack = obj.get("attack-reference")
    if attack:
        registro["attack"] = {"id": _texto(attack.get("id")), "url": _texto(attack.get("url"))}
    return registro


def normalizar(doc: dict) -> dict:
    """Convierte el YAML oficial (formato 6.x) en la estructura del programa."""
    if not isinstance(doc, dict):
        raise ErrorATLAS("el fichero no es un documento ATLAS")
    formato = _texto(doc.get("format-version"))
    if not formato.startswith(FORMATOS_ADMITIDOS):
        raise ErrorATLAS(f"format-version {formato!r} no admitida (se esperaba 6.x)")
    # `entities` y `software` aparecen a partir del formato 6.1.
    for clave in ("collection", "tactics", "techniques", "mitigations", "case-studies",
                  "relationships"):
        if not doc.get(clave):
            raise ErrorATLAS(f"falta la sección obligatoria {clave!r}")

    base: dict = {
        "esquema": ESQUEMA,
        "version": _texto(doc["collection"].get("version")),
        "fecha_publicacion": _fecha(doc["collection"].get("modified-date")),
        "formato": formato,
    }
    for origen, (destino, _) in SECCIONES.items():
        base[destino] = {}
        for clave, obj in (doc.get(origen) or {}).items():
            if obj.get("id") != clave:
                raise ErrorATLAS(f"{origen}: la clave {clave} no coincide con su id")
            base[destino][clave] = _base(obj)

    for clave, obj in doc["techniques"].items():
        reg = base["tecnicas"][clave]
        reg.update(madurez=_texto(obj.get("maturity")),
                   plataformas=sorted(obj.get("platforms") or []),
                   tacticas=[], padre=None, subtecnicas=[], mitigaciones=[], casos=[],
                   software=[])
    for clave, obj in doc["mitigations"].items():
        base["mitigaciones"][clave].update(
            categorias=sorted(obj.get("categories") or []),
            fases=sorted(obj.get("lifecycle-phases") or []),
            tecnicas=[])
    for clave, obj in doc["case-studies"].items():
        base["casos"][clave].update(
            tipo=_texto(obj.get("type")), objetivo=_texto(obj.get("target")),
            actor=_texto(obj.get("actor")), notificado_por=_texto(obj.get("reporter")),
            inicio=_fecha(obj.get("start-date")),
            granularidad=_texto(obj.get("start-date-granularity")),
            fin=_fecha(obj.get("end-date")),
            pasos=[], entidades=[], software=[])
    for clave, obj in (doc.get("entities") or {}).items():
        base["entidades"][clave]["tipo"] = _texto(obj.get("entity-type"))
        base["entidades"][clave].update(casos=[], usa=[])
    for clave, obj in (doc.get("software") or {}).items():
        base["software"][clave].update(
            tipo=_texto(obj.get("software-type")),
            categorias=sorted(obj.get("software-categories") or []),
            alias=sorted(_texto(a.get("name") if isinstance(a, dict) else a)
                         for a in (obj.get("aliases") or [])),
            tecnicas=[], casos=[])

    _aplicar_relaciones(base, doc["relationships"])
    return base


def _buscar(base: dict, coleccion: str, clave: str, contexto: str) -> dict:
    try:
        return base[coleccion][clave]
    except KeyError:
        raise ErrorATLAS(f"relación rota: {contexto} apunta a {clave}, que no existe") from None


def _aplicar_relaciones(base: dict, relaciones: dict) -> None:
    orden_tacticas: dict[int, str] = {}
    for origen, grupos in relaciones.items():
        for tipo, lista in grupos.items():
            for rel in lista:
                destino = rel.get("target")
                texto = _texto(rel.get("description")).strip()
                ctx = f"{origen} -{tipo}->"
                if tipo == "achieves":
                    t = _buscar(base, "tecnicas", origen, ctx)
                    _buscar(base, "tacticas", destino, ctx)
                    t["tacticas"].append(destino)
                elif tipo == "specializes":
                    hija = _buscar(base, "tecnicas", origen, ctx)
                    padre = _buscar(base, "tecnicas", destino, ctx)
                    hija["padre"] = destino
                    padre["subtecnicas"].append(origen)
                elif tipo == "mitigates":
                    m = _buscar(base, "mitigaciones", origen, ctx)
                    t = _buscar(base, "tecnicas", destino, ctx)
                    m["tecnicas"].append({"id": destino, "uso": texto})
                    t["mitigaciones"].append(origen)
                elif tipo == "employs":
                    c = _buscar(base, "casos", origen, ctx)
                    t = _buscar(base, "tecnicas", destino, ctx)
                    tactica = _texto(rel.get("tactic"))
                    if tactica:
                        _buscar(base, "tacticas", tactica, ctx)
                    c["pasos"].append({"paso": _texto(rel.get("step-id")), "tecnica": destino,
                                       "tactica": tactica, "descripcion": texto,
                                       "sigue": list(rel.get("leads-to") or [])})
                    t["casos"].append(origen)
                elif tipo in ("attributed-to", "reported-by"):
                    c = _buscar(base, "casos", origen, ctx)
                    e = _buscar(base, "entidades", destino, ctx)
                    papel = "atribuido" if tipo == "attributed-to" else "notificado"
                    c["entidades"].append({"id": destino, "papel": papel,
                                           "proposito": _texto(rel.get("activity-purpose"))})
                    e["casos"].append(origen)
                elif tipo == "implements":
                    s = _buscar(base, "software", origen, ctx)
                    t = _buscar(base, "tecnicas", destino, ctx)
                    s["tecnicas"].append(destino)
                    t["software"].append(origen)
                elif tipo == "uses":
                    # Caso -> software, o entidad -> técnica/software.
                    if origen.startswith("AML.CS"):
                        c = _buscar(base, "casos", origen, ctx)
                        s = _buscar(base, "software", destino, ctx)
                        c["software"].append(destino)
                        s["casos"].append(origen)
                    else:
                        e = _buscar(base, "entidades", origen, ctx)
                        coleccion = "software" if destino.startswith("AML.S") else "tecnicas"
                        _buscar(base, coleccion, destino, ctx)
                        e["usa"].append(destino)
                elif tipo == "sequences":
                    _buscar(base, "tacticas", destino, ctx)
                    orden_tacticas[int(rel.get("position", 0))] = destino
                else:
                    raise ErrorATLAS(f"tipo de relación desconocido: {tipo}")

    for t in base["tecnicas"].values():
        for campo in ("tacticas", "subtecnicas", "mitigaciones", "casos", "software"):
            t[campo] = sorted(set(t[campo]))
    for m in base["mitigaciones"].values():
        m["tecnicas"].sort(key=lambda x: x["id"])
    for c in base["casos"].values():
        c["software"] = sorted(set(c["software"]))
        c["entidades"].sort(key=lambda x: (x["id"], x["papel"]))
        c["pasos"].sort(key=lambda p: (p["paso"], p["tecnica"]))
    for s in base["software"].values():
        s["tecnicas"] = sorted(set(s["tecnicas"]))
        s["casos"] = sorted(set(s["casos"]))
    for e in base["entidades"].values():
        e["casos"] = sorted(set(e["casos"]))
        e["usa"] = sorted(set(e["usa"]))
    base["orden_tacticas"] = [orden_tacticas[p] for p in sorted(orden_tacticas)]


# --------------------------------------------------------------------------
# Validación e índices
# --------------------------------------------------------------------------
def validar(base: dict) -> list[str]:
    """Integridad estructural de la base normalizada. Lista vacía = correcta."""
    errores: list[str] = []
    for _, (coleccion, patron) in SECCIONES.items():
        for clave, reg in base.get(coleccion, {}).items():
            if not re.fullmatch(patron, clave):
                errores.append(f"{coleccion}: identificador con formato inválido: {clave}")
            if reg.get("id") != clave or not reg.get("nombre"):
                errores.append(f"{coleccion}: registro incompleto: {clave}")
    for coleccion in ("tacticas", "tecnicas", "mitigaciones", "casos"):
        if not base.get(coleccion):
            errores.append(f"colección vacía: {coleccion}")
    for clave, t in base.get("tecnicas", {}).items():
        if not t["tacticas"]:
            errores.append(f"técnica sin táctica: {clave}")
        if "." in clave.removeprefix("AML.") and t["padre"] != clave.rsplit(".", 1)[0]:
            errores.append(f"subtécnica sin técnica padre coherente: {clave}")
    if sorted(base.get("orden_tacticas", [])) != sorted(base.get("tacticas", {})):
        errores.append("el orden de la matriz no incluye todas las tácticas")
    return errores


def indices(base: dict) -> dict:
    por_tactica: dict[str, list[str]] = {t: [] for t in base["tacticas"]}
    for clave, t in base["tecnicas"].items():
        for tac in t["tacticas"]:
            por_tactica[tac].append(clave)
    por_attack = {
        reg["attack"]["id"]: reg["id"]
        for coleccion in ("tacticas", "tecnicas", "mitigaciones")
        for reg in base[coleccion].values() if reg.get("attack")
    }
    return {"por_tactica": {k: sorted(v) for k, v in por_tactica.items()},
            "por_attack": por_attack}


def conteos(base: dict) -> dict:
    tecnicas = base["tecnicas"]
    subs = sum(1 for t in tecnicas.values() if t["padre"])
    salida = {c: len(base[c]) for c in COLECCIONES}
    salida.update(tecnicas=len(tecnicas) - subs, subtecnicas=subs)
    return salida


# Campos que expresan relaciones declaradas por el objeto. Las listas inversas (casos o
# subtécnicas de una técnica) se omiten: repetirían cada cambio en los dos extremos.
RELACIONES = {
    "tecnicas": ("tacticas", "padre", "mitigaciones", "madurez", "plataformas"),
    "mitigaciones": ("tecnicas",),
    "casos": ("pasos", "software", "entidades"),
    "software": ("tecnicas",),
    "entidades": ("usa",),
}


def _comparable(campo: str, valor):
    """Reduce una relación a los identificadores, sin los textos que la acompañan."""
    if campo == "pasos":
        return sorted((p["tecnica"], p["tactica"]) for p in valor or [])
    if campo in ("tecnicas", "entidades"):
        return sorted(v["id"] if isinstance(v, dict) else v for v in valor or [])
    return valor


def diferencias(anterior: dict, nueva: dict) -> dict:
    """Altas, bajas, renombrados y modificaciones entre dos bases normalizadas."""
    salida: dict = {"desde": anterior["version"], "hasta": nueva["version"]}
    for coleccion in COLECCIONES:
        a, n = anterior.get(coleccion, {}), nueva.get(coleccion, {})
        comunes = sorted(set(a) & set(n))
        salida[coleccion] = {
            "nuevos": [[k, n[k]["nombre"]] for k in sorted(set(n) - set(a))],
            "retirados": [[k, a[k]["nombre"]] for k in sorted(set(a) - set(n))],
            "renombrados": [[k, a[k]["nombre"], n[k]["nombre"]]
                            for k in comunes if a[k]["nombre"] != n[k]["nombre"]],
            "modificados": [k for k in comunes
                            if a[k]["modificado"] != n[k]["modificado"]
                            or a[k]["descripcion"] != n[k]["descripcion"]],
            "relaciones": [[k, cambiados] for k in comunes if (cambiados := [
                c for c in RELACIONES.get(coleccion, ())
                if _comparable(c, a[k].get(c)) != _comparable(c, n[k].get(c))])],
        }
    return salida


def reemplazos_del_changelog(changelog: str, retirados: set[str]) -> dict:
    """Extrae del CHANGELOG oficial a dónde se movió cada identificador retirado.

    Solo registra lo que el CHANGELOG dice expresamente (`moved from ... (AML.T...)`
    o `Previously "..."`); lo que no declare queda sin reemplazo.
    """
    salida: dict[str, dict] = {}
    destino, version = None, ""
    for linea in changelog.splitlines():
        cabecera = re.match(r"##\s*\[(\d{4}\.\d{2}(?:\.\d+)?)\]", linea)
        if cabecera:
            version = cabecera.group(1)
        m = re.search(r"\]\(/techniques/(AML\.T\d{4}(?:\.\d{3})?)\)", linea)
        if m:
            destino = m.group(1)
        mov = re.search(r"moved from \"[^\"]+\" \((AML\.T\d{4}(?:\.\d{3})?)\)", linea)
        if mov and destino and mov.group(1) in retirados:
            salida.setdefault(mov.group(1), {"reemplazo": destino, "version": version,
                                             "evidencia": linea.strip(" -")})
    return salida


# --------------------------------------------------------------------------
# Lectura y escritura de la instantánea
# --------------------------------------------------------------------------
def escribir_instantanea(crudo: bytes, base: dict, procedencia: dict,
                         destino: Path = INSTANTANEA) -> None:
    """Construye la instantánea aparte y solo entonces sustituye a la anterior."""
    errores = validar(base)
    if errores:
        raise ErrorATLAS("datos inválidos:\n  " + "\n  ".join(errores[:20]))
    ficheros = {
        "ATLAS.yaml.gz": gzip.compress(crudo, mtime=0),
        "atlas.json": volcar_json(base),
        "indices.json": volcar_json(indices(base)),
    }
    procedencia = dict(procedencia, esquema=ESQUEMA, version=base["version"],
                       fecha_publicacion=base["fecha_publicacion"], formato=base["formato"],
                       conteos=conteos(base), sha256_yaml=sha256(crudo),
                       huellas={n: sha256(d) for n, d in ficheros.items() if n.endswith(".json")})
    ficheros["PROCEDENCIA.json"] = volcar_json(procedencia)

    destino.parent.mkdir(parents=True, exist_ok=True)
    nueva = destino.with_name(destino.name + ".nueva")
    previa = destino.with_name(destino.name + ".previa")
    for sobrante in (nueva, previa):
        if sobrante.exists():
            shutil.rmtree(sobrante)
    nueva.mkdir()
    for nombre, datos in ficheros.items():
        (nueva / nombre).write_bytes(datos)
    if destino.exists():
        os.replace(destino, previa)
    try:
        os.replace(nueva, destino)
    except OSError:
        if previa.exists():
            os.replace(previa, destino)
        raise
    if previa.exists():
        shutil.rmtree(previa)


def verificar_huellas(directorio: Path = INSTANTANEA) -> list[str]:
    """Comprueba que lo guardado es lo que dice PROCEDENCIA.json (sin red ni PyYAML)."""
    try:
        proc = json.loads((directorio / "PROCEDENCIA.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"PROCEDENCIA.json ilegible: {exc}"]
    errores = []
    for nombre, esperado in proc.get("huellas", {}).items():
        fichero = directorio / nombre
        if not fichero.is_file():
            errores.append(f"falta {nombre}")
        elif sha256(fichero.read_bytes()) != esperado:
            errores.append(f"huella distinta en {nombre}: se editó a mano o está truncado")
    try:
        crudo = gzip.decompress((directorio / "ATLAS.yaml.gz").read_bytes())
        if sha256(crudo) != proc.get("sha256_yaml"):
            errores.append("huella distinta en el YAML oficial")
    except (OSError, EOFError) as exc:
        errores.append(f"ATLAS.yaml.gz ilegible: {exc}")
    return errores


class BaseATLAS:
    """Acceso de solo lectura a la instantánea local."""

    def __init__(self, datos: dict, procedencia: dict | None = None):
        self.datos = datos
        self.procedencia = procedencia or {}

    @classmethod
    def cargar(cls, directorio: Path = INSTANTANEA) -> "BaseATLAS":
        ruta = directorio / "atlas.json"
        if not ruta.is_file():
            raise FileNotFoundError(
                "no hay instantánea de ATLAS; ejecute: python scripts/atlas_kb.py importar --descargar")
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        proc = directorio / "PROCEDENCIA.json"
        return cls(datos, json.loads(proc.read_text(encoding="utf-8")) if proc.is_file() else {})

    @property
    def version(self) -> str:
        return self.datos["version"]

    def coleccion_de(self, identificador: str) -> str | None:
        for coleccion, patron in SECCIONES.values():
            if re.fullmatch(patron, identificador):
                return coleccion
        return None

    def existe(self, identificador: str) -> bool:
        coleccion = self.coleccion_de(identificador)
        return bool(coleccion) and identificador in self.datos[coleccion]

    def obtener(self, identificador: str) -> dict:
        identificador = identificador.strip().upper()
        if not identificador.startswith("AML."):
            identificador = "AML." + identificador
        coleccion = self.coleccion_de(identificador)
        if coleccion is None:
            raise ValueError(f"identificador ATLAS no reconocido: {identificador}")
        try:
            return self.datos[coleccion][identificador]
        except KeyError:
            raise KeyError(f"{identificador} no existe en ATLAS {self.version}") from None

    def buscar(self, consulta: str, traducciones: dict | None = None) -> list[dict]:
        """Busca todas las palabras en id, nombre oficial, traducción y descripción."""
        palabras = plano(consulta).split()
        if not palabras:
            return []
        traducciones = traducciones or {}
        en_nombre, en_texto = [], []
        for coleccion in COLECCIONES:
            for clave, reg in self.datos[coleccion].items():
                nombre = plano(f"{clave} {reg['nombre']} {traducciones.get(clave, '')}")
                if all(p in nombre for p in palabras):
                    en_nombre.append(reg)
                elif all(p in nombre + " " + plano(reg["descripcion"]) for p in palabras):
                    en_texto.append(reg)
        return en_nombre + en_texto


def cargar_pedagogico(nombre: str, defecto=None):
    ruta = PEDAGOGICO / nombre
    if not ruta.is_file():
        return {} if defecto is None else defecto
    return json.loads(ruta.read_text(encoding="utf-8"))
