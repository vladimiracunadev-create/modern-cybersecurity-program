#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera el explorador estático de MITRE ATLAS (site/atlas/index.html).

Una sola página autocontenida: datos incrustados, sin dependencias externas, sin
servidor y sin peticiones de red. La invoca `generar_sitio.py`; también puede
ejecutarse sola:  python scripts/generar_atlas_web.py [directorio_de_salida]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import atlas_kb as K  # noqa: E402
import atlas_lib as L  # noqa: E402

_ENLACE_MD = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_CITA = re.compile(r"\[\[[^\]]*\]\]")


def _limpio(texto: str) -> str:
    """La descripción oficial trae enlaces Markdown relativos a atlas.mitre.org."""
    return _CITA.sub("", _ENLACE_MD.sub(r"\1", texto)).strip()


def _titulo_clase(ruta: str) -> str:
    for linea in (L.RAIZ / ruta).read_text(encoding="utf-8").splitlines():
        if linea.startswith("# "):
            return linea[2:].strip()
    return ruta


def datos_web() -> dict:
    base = L.BaseATLAS.cargar()
    d = base.datos
    es = L.cargar_pedagogico("traducciones-es.json").get("nombres", {})
    citas = K.citas_por_clase()
    labs: dict[str, list[str]] = {}
    for nombre, decl in K.declaraciones_de_laboratorio():
        for campo in ("tecnicas", "mitigaciones"):
            for ident in decl.get(campo, {}):
                labs.setdefault(ident, []).append(nombre)
    relaciones: dict[str, list] = {}
    for r in L.cargar_pedagogico("relaciones-marcos.json").get("relaciones", []):
        relaciones.setdefault(r["atlas"], []).append([r["marco"], r["destino"], r["confianza"]])
    titulos: dict[str, str] = {}
    objetos: dict[str, dict] = {}
    for coleccion in ("tacticas", "tecnicas", "mitigaciones", "casos", "software"):
        for ident, reg in d[coleccion].items():
            obj = {"n": reg["nombre"], "d": _limpio(reg["descripcion"])}
            if ident in es:
                obj["es"] = es[ident]
            for origen, destino in (("tacticas", "ta"), ("padre", "p"), ("subtecnicas", "sub"),
                                    ("madurez", "mad"), ("plataformas", "pl"), ("casos", "cs"),
                                    ("mitigaciones", "mi"), ("tipo", "tipo"), ("inicio", "f"),
                                    ("categorias", "cat"), ("software", "sw")):
                if reg.get(origen):
                    obj[destino] = reg[origen]
            if coleccion == "mitigaciones":
                obj["te"] = [t["id"] for t in reg["tecnicas"]]
            if coleccion in ("casos", "software"):
                obj["te"] = sorted({p["tecnica"] for p in reg["pasos"]}) if coleccion == "casos" \
                    else reg["tecnicas"]
            if reg.get("attack"):
                obj["attack"] = [reg["attack"]["id"], reg["attack"]["url"]]
            if ident in citas:
                rutas = sorted(citas[ident]["citan"], key=lambda r: r.split("/")[2])
                obj["cl"] = rutas
                for r in rutas:
                    titulos.setdefault(r, _titulo_clase(r))
            if ident in labs:
                obj["lab"] = sorted(labs[ident])
            if ident in relaciones:
                obj["rel"] = relaciones[ident]
            objetos[ident] = obj
    return {"version": d["version"], "fecha": d["fecha_publicacion"], "orden": d["orden_tacticas"],
            "objetos": objetos, "clases": titulos}


PLANTILLA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Explorador MITRE ATLAS · Ciberseguridad Moderna</title>
<style>
:root{color-scheme:light dark;--bg:#fff;--bg2:#f4f6f8;--txt:#14181d;--mut:#57606a;--bor:#d0d7de;--acc:#1f6f47}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--bg2:#161b22;--txt:#e6edf3;--mut:#9aa7b2;--bor:#30363d;--acc:#3fb950}}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;line-height:1.55;background:var(--bg);color:var(--txt)}
main{max-width:1100px;margin:0 auto;padding:1rem 1rem 4rem}
a{color:var(--acc)}
h1{margin:.5rem 0;font-size:1.6rem}h2{font-size:1.2rem}h3{font-size:1rem;margin:1rem 0 .3rem}
.mut{color:var(--mut);font-size:.9rem}
.aviso{background:var(--bg2);border:1px solid var(--bor);border-radius:8px;padding:.6rem .8rem;font-size:.9rem}
.controles{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:.6rem;margin:1rem 0}
label{display:block;font-size:.8rem;color:var(--mut)}
input,select{width:100%;padding:.45rem;border:1px solid var(--bor);border-radius:6px;background:var(--bg);color:var(--txt);font:inherit}
button{font:inherit;cursor:pointer;border:1px solid var(--bor);background:var(--bg2);color:var(--txt);border-radius:6px;padding:.35rem .6rem}
button[aria-pressed="true"]{border-color:var(--acc);box-shadow:inset 0 -3px 0 var(--acc)}
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.pestanas{display:flex;flex-wrap:wrap;gap:.4rem}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:1rem}
@media (max-width:760px){.cols{grid-template-columns:minmax(0,1fr)}}
ul.lista{list-style:none;margin:0;padding:0;max-height:70vh;overflow:auto;border:1px solid var(--bor);border-radius:8px}
ul.lista li button{width:100%;text-align:left;border:0;border-bottom:1px solid var(--bor);border-radius:0;background:transparent}
.grupo{padding:.4rem .6rem;background:var(--bg2);font-weight:600;font-size:.9rem}
#detalle{border:1px solid var(--bor);border-radius:8px;padding:.8rem 1rem;min-height:12rem;overflow-wrap:anywhere}
.id{font-family:ui-monospace,Consolas,monospace;font-size:.85rem;color:var(--mut)}
.chip{display:inline-block;border:1px solid var(--bor);border-radius:999px;padding:.05rem .5rem;font-size:.78rem;margin:.1rem .2rem .1rem 0}
.enlaces button{margin:.15rem .2rem .15rem 0;font-size:.85rem;text-align:left}
</style>
</head>
<body>
<main>
<p class="mut"><a href="../index.html">Inicio</a> · <a href="../classes/README.html">Clases</a> · <a href="../knowledge/mitre-atlas/README.html">Sobre esta base</a></p>
<h1>Explorador de MITRE ATLAS</h1>
<p class="aviso">Datos oficiales de <a href="https://atlas.mitre.org/">MITRE ATLAS</a> <strong>__VERSION__</strong> (publicada el __FECHA__), bajo Apache-2.0.
Los nombres en español, la columna de clases, los laboratorios y las relaciones con otros marcos son <strong>aportes educativos del programa</strong>, no contenido de MITRE.
Los textos oficiales se muestran en inglés.</p>
<div class="pestanas" role="group" aria-label="Qué explorar">
<button type="button" data-v="tecnicas" aria-pressed="true">Técnicas</button>
<button type="button" data-v="mitigaciones" aria-pressed="false">Mitigaciones</button>
<button type="button" data-v="casos" aria-pressed="false">Casos de estudio</button>
<button type="button" data-v="software" aria-pressed="false">Software</button>
<button type="button" data-v="cobertura" aria-pressed="false">Cobertura formativa</button>
</div>
<div class="controles">
<div><label for="q">Buscar (ID, inglés o español)</label><input id="q" type="search" autocomplete="off"></div>
<div><label for="ta">Táctica</label><select id="ta"><option value="">Todas</option></select></div>
<div><label for="pl">Plataforma</label><select id="pl"><option value="">Todas</option></select></div>
<div><label for="mad">Madurez</label><select id="mad"><option value="">Todas</option><option>Realized</option><option>Demonstrated</option><option>Feasible</option></select></div>
<div><label for="cob">En el programa</label><select id="cob"><option value="">Todo</option><option value="cl">Con clase</option><option value="lab">Con laboratorio probado</option><option value="no">Sin clase</option></select></div>
</div>
<p class="mut" id="cuenta" aria-live="polite"></p>
<div class="cols">
<ul class="lista" id="lista"></ul>
<section id="detalle" aria-live="polite" tabindex="-1"><p class="mut">Elige un elemento de la lista.</p></section>
</div>
<noscript><p>Este explorador necesita JavaScript. La misma información se consulta sin él con <code>python scripts/atlas_kb.py</code>.</p></noscript>
</main>
<script type="application/json" id="datos">__DATOS__</script>
<script>
(function(){
"use strict";
var D = JSON.parse(document.getElementById("datos").textContent), O = D.objetos;
var $ = function(id){ return document.getElementById(id); };
var vista = "tecnicas";
var PREFIJO = {tecnicas:/^AML\\.T\\d/, mitigaciones:/^AML\\.M\\d/, casos:/^AML\\.CS/, software:/^AML\\.S\\d/};
var RUTA = {TA:"tactics", CS:"studies", T:"techniques", M:"mitigations", S:"software"};
function plano(s){ return String(s).toLowerCase().normalize("NFKD").replace(/[\\u0300-\\u036f]/g,""); }
function nodo(tag, texto, clase){ var e=document.createElement(tag); if(texto!==undefined)e.textContent=texto; if(clase)e.className=clase; return e; }
function corto(o){ return o.es ? o.es+" · "+o.n : o.n; }
// Una subtécnica se llama «Directa» o «Memoria»: sin el padre no se entiende ni se encuentra.
function nombre(id){ var o=O[id]; if(!o) return id; var m=o.p && O[o.p]; return m ? (m.es||m.n)+" › "+corto(o) : corto(o); }
function oficial(id){ var m=id.match(/^AML\\.(TA|CS|T|M|S)/); return "https://atlas.mitre.org/"+RUTA[m[1]]+"/"+id; }
D.orden.forEach(function(t){ var o=nodo("option", nombre(t)); o.value=t; $("ta").appendChild(o); });
Object.keys(O).reduce(function(s,k){ (O[k].pl||[]).forEach(function(p){ s.add(p); }); return s; }, new Set())
  .forEach(function(p){ var o=nodo("option",p); o.value=p; $("pl").appendChild(o); });

function pasa(id){
  var o=O[id], q=plano($("q").value).split(/\\s+/).filter(Boolean);
  var padre=o.p && O[o.p] ? O[o.p].n+" "+(O[o.p].es||"") : "";
  var texto=plano(id+" "+padre+" "+o.n+" "+(o.es||"")+" "+o.d);
  if(!q.every(function(p){ return texto.indexOf(p)>=0; })) return false;
  var cob=$("cob").value;
  if(cob==="cl" && !o.cl) return false;
  if(cob==="lab" && !o.lab) return false;
  if(cob==="no" && o.cl) return false;
  if(vista==="tecnicas"){
    if($("ta").value && (o.ta||[]).indexOf($("ta").value)<0) return false;
    if($("pl").value && (o.pl||[]).indexOf($("pl").value)<0) return false;
    if($("mad").value && o.mad!==$("mad").value) return false;
  }
  return true;
}
function item(id){
  var li=nodo("li"), b=nodo("button");
  b.type="button";
  b.appendChild(nodo("span", id+" ", "id"));
  b.appendChild(document.createTextNode(nombre(id)));
  b.addEventListener("click", function(){ abrir(id, true); });
  li.appendChild(b); return li;
}
function pintar(){
  var lista=$("lista"); lista.textContent="";
  ["ta","pl","mad"].forEach(function(c){ $(c).disabled = vista!=="tecnicas"; });
  if(vista==="cobertura"){ cobertura(lista); return; }
  var ids=Object.keys(O).filter(function(k){ return PREFIJO[vista].test(k) && pasa(k); }).sort();
  ids.forEach(function(k){ lista.appendChild(item(k)); });
  $("cuenta").textContent=ids.length+" resultado(s)";
}
function cobertura(lista){
  var tec=Object.keys(O).filter(function(k){ return PREFIJO.tecnicas.test(k); });
  var con=tec.filter(function(k){ return O[k].cl; }), lab=tec.filter(function(k){ return O[k].lab; });
  $("cuenta").textContent=con.length+" de "+tec.length+" técnicas citadas en clases; "+lab.length+" con prueba de laboratorio. Citar no es dominar ni detectar.";
  D.orden.forEach(function(t){
    var ids=tec.filter(function(k){ return (O[k].ta||[]).indexOf(t)>=0; });
    var n=ids.filter(function(k){ return O[k].cl; }).length;
    var li=nodo("li"); var g=nodo("div", nombre(t)+": "+n+" de "+ids.length, "grupo");
    var p=document.createElement("progress"); p.max=ids.length; p.value=n; p.style.width="100%";
    p.setAttribute("aria-label", nombre(t));
    li.appendChild(g); li.appendChild(p); lista.appendChild(li);
  });
}
function grupo(det, titulo, ids){
  if(!ids || !ids.length) return;
  det.appendChild(nodo("h3", titulo+" ("+ids.length+")"));
  var d=nodo("div", undefined, "enlaces");
  ids.forEach(function(i){ var b=nodo("button", i+" "+nombre(i)); b.type="button"; b.addEventListener("click", function(){ abrir(i, true); }); d.appendChild(b); });
  det.appendChild(d);
}
function enlaces(det, titulo, pares){
  if(!pares.length) return;
  det.appendChild(nodo("h3", titulo));
  var ul=nodo("ul");
  pares.forEach(function(p){ var li=nodo("li"), a=nodo("a", p[0]); a.href=p[1]; li.appendChild(a); ul.appendChild(li); });
  det.appendChild(ul);
}
function abrir(id, enfocar){
  var o=O[id]; if(!o) return;
  var det=$("detalle"); det.textContent="";
  det.appendChild(nodo("div", id, "id"));
  det.appendChild(nodo("h2", nombre(id)));
  [o.mad && "Madurez: "+o.mad, o.tipo, o.f && "Inicio: "+o.f].concat(o.pl||[], o.cat||[]).filter(Boolean)
    .forEach(function(c){ det.appendChild(nodo("span", c, "chip")); });
  o.d.split(/\\n\\n+/).forEach(function(p){ var e=nodo("p", p); e.lang="en"; det.appendChild(e); });
  if(o.p) grupo(det, "Técnica padre", [o.p]);
  grupo(det, "Tácticas", o.ta); grupo(det, "Subtécnicas", o.sub); grupo(det, "Mitigaciones asociadas por ATLAS", o.mi);
  grupo(det, "Técnicas", o.te); grupo(det, "Casos de estudio", o.cs); grupo(det, "Software", o.sw);
  enlaces(det, "Clases (programa)", (o.cl||[]).map(function(r){ return [D.clases[r]||r, "../"+r.replace(/\\.md$/, ".html")]; }));
  enlaces(det, "Laboratorios (programa)", (o.lab||[]).map(function(l){ return [l, "../labs/"+l+"/README.html"]; }));
  if(o.rel){
    det.appendChild(nodo("h3", "Relaciones educativas (parciales, no oficiales)"));
    var ul=nodo("ul"); o.rel.forEach(function(r){ ul.appendChild(nodo("li", r[0]+": "+r[1]+" (confianza "+r[2]+")")); }); det.appendChild(ul);
  }
  var fuentes=[["Ficha oficial en atlas.mitre.org", oficial(id)]];
  if(o.attack) fuentes.push(["Referencia oficial a ATT&CK "+o.attack[0], o.attack[1]]);
  enlaces(det, "Fuentes", fuentes);
  if(location.hash!=="#"+id) history.replaceState(null, "", "#"+id);
  if(enfocar) det.focus();
}
document.querySelectorAll("[data-v]").forEach(function(b){
  b.addEventListener("click", function(){
    vista=b.dataset.v;
    document.querySelectorAll("[data-v]").forEach(function(x){ x.setAttribute("aria-pressed", String(x===b)); });
    pintar();
  });
});
["q","ta","pl","mad","cob"].forEach(function(c){ $(c).addEventListener("input", pintar); });
window.addEventListener("hashchange", function(){ abrir(location.hash.slice(1), true); });
pintar();
if(location.hash) abrir(location.hash.slice(1), false);
})();
</script>
</body>
</html>
"""


def construir() -> str:
    datos = datos_web()
    # «<» escapado: ningún texto oficial puede cerrar la etiqueta <script>.
    incrustado = json.dumps(datos, ensure_ascii=False, sort_keys=True,
                            separators=(",", ":")).replace("<", "\\u003c")
    return (PLANTILLA.replace("__VERSION__", datos["version"])
            .replace("__FECHA__", datos["fecha"]).replace("__DATOS__", incrustado))


def escribir(salida: Path) -> Path:
    destino = Path(salida) / "atlas" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(construir(), encoding="utf-8", newline="\n")
    return destino


if __name__ == "__main__":
    ruta = escribir(Path(sys.argv[1]) if len(sys.argv) > 1 else L.RAIZ / "site")
    print(f"Explorador ATLAS: {ruta} ({ruta.stat().st_size // 1024} KiB)")
