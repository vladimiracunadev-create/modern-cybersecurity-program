"""Pruebas de la base MITRE ATLAS: normalización, integridad, actualización y modo sin red.

Usan un documento ATLAS sintético (identificadores ficticios en el rango 9xxx) para
ejercitar los casos de fallo, y la instantánea real para comprobar su integridad.
Ninguna prueba toca la red.
"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import atlas_kb as K  # noqa: E402
import atlas_lib as L  # noqa: E402

TA, T, SUB, M, CS = ("AML.TA9000", "AML.T9000", "AML.T9000.000", "AML.M9000", "AML.CS9000")


def _obj(ident: str, nombre: str, **extra) -> dict:
    return {"id": ident, "name": nombre, "description": f"Sintético: {nombre}",
            "created-date": "2026-01-01", "modified-date": "2026-01-01", "references": [], **extra}


def documento() -> dict:
    return {
        "format-version": "6.2.0",
        "collection": {"version": "2099.01", "modified-date": "2099-01-01"},
        "tactics": {TA: _obj(TA, "Táctica sintética")},
        "techniques": {T: _obj(T, "Técnica sintética", maturity="Feasible", platforms=["Cyber"]),
                       SUB: _obj(SUB, "Sub sintética", maturity="Feasible", platforms=["Cyber"])},
        "mitigations": {M: _obj(M, "Control sintético", categories=[], **{"lifecycle-phases": []})},
        "case-studies": {CS: _obj(CS, "Caso sintético", type="Exercise", target="ninguno",
                                  **{"start-date": "2099-01-01"})},
        "relationships": {
            "ATLAS-matrix": {"sequences": [{"target": TA, "position": 1}]},
            T: {"achieves": [{"target": TA}]},
            SUB: {"achieves": [{"target": TA}], "specializes": [{"target": T}]},
            M: {"mitigates": [{"target": T, "description": "uso"}]},
            CS: {"employs": [{"target": SUB, "tactic": TA, "step-id": "S00"}]},
        },
    }


class NormalizacionTest(unittest.TestCase):
    def test_resuelve_relaciones_en_ambos_sentidos(self):
        base = L.normalizar(documento())
        self.assertEqual(base["tecnicas"][SUB]["padre"], T)
        self.assertEqual(base["tecnicas"][T]["subtecnicas"], [SUB])
        self.assertEqual(base["tecnicas"][T]["mitigaciones"], [M])
        self.assertEqual(base["tecnicas"][SUB]["casos"], [CS])
        self.assertEqual(L.validar(base), [])
        self.assertEqual(L.indices(base)["por_tactica"][TA], [T, SUB])

    def test_rechaza_relacion_rota_formato_desconocido_y_secciones_vacias(self):
        roto = documento()
        roto["relationships"][M]["mitigates"][0]["target"] = "AML.T9999"
        for doc in (roto, dict(documento(), **{"format-version": "7.0.0"}),
                    dict(documento(), techniques={}), "no es un diccionario"):
            with self.assertRaises(L.ErrorATLAS):
                L.normalizar(doc)

    def test_diferencias_detecta_altas_bajas_y_renombrados(self):
        antes = L.normalizar(documento())
        despues = copy.deepcopy(antes)
        despues["version"] = "2099.02"
        despues["tecnicas"][T]["nombre"] = "Otro nombre"
        del despues["tecnicas"][SUB]
        dif = L.diferencias(antes, despues)
        self.assertEqual(dif["tecnicas"]["retirados"], [[SUB, "Sub sintética"]])
        self.assertEqual(dif["tecnicas"]["renombrados"], [[T, "Técnica sintética", "Otro nombre"]])
        self.assertEqual(dif["tecnicas"]["nuevos"], [])

    def test_diferencias_detecta_relaciones_sin_cambio_de_ficha(self):
        antes = L.normalizar(documento())
        despues = copy.deepcopy(antes)
        despues["version"] = "2099.02"
        despues["tecnicas"][T]["mitigaciones"] = []
        dif = L.diferencias(antes, despues)
        self.assertEqual(dif["tecnicas"]["modificados"], [])
        self.assertIn([T, ["mitigaciones"]], dif["tecnicas"]["relaciones"])

    def test_reemplazos_solo_si_el_changelog_los_declara(self):
        texto = ('## [2099.02]()\n  - [Nueva](/techniques/AML.T9001)\n'
                 '    - moved from "Vieja" (AML.T9000.000)\n')
        mapa = L.reemplazos_del_changelog(texto, {"AML.T9000.000", "AML.T9000"})
        self.assertEqual(mapa["AML.T9000.000"]["reemplazo"], "AML.T9001")
        self.assertEqual(mapa["AML.T9000.000"]["version"], "2099.02")
        self.assertNotIn("AML.T9000", mapa)


class InstantaneaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.destino = Path(self.tmp.name) / "instantanea"
        self.base = L.normalizar(documento())
        L.escribir_instantanea(b"yaml sintetico", self.base, {"url": "x"}, self.destino)

    def test_escritura_determinista_y_verificable(self):
        primera = {p.name: p.read_bytes() for p in self.destino.iterdir()}
        L.escribir_instantanea(b"yaml sintetico", self.base, {"url": "x"}, self.destino)
        self.assertEqual(primera, {p.name: p.read_bytes() for p in self.destino.iterdir()})
        self.assertEqual(L.verificar_huellas(self.destino), [])

    def test_datos_invalidos_no_destruyen_la_base_vigente(self):
        antes = (self.destino / "atlas.json").read_bytes()
        mala = copy.deepcopy(self.base)
        mala["tecnicas"] = {}
        with self.assertRaises(L.ErrorATLAS):
            L.escribir_instantanea(b"otro", mala, {}, self.destino)
        self.assertEqual((self.destino / "atlas.json").read_bytes(), antes)
        self.assertEqual(L.verificar_huellas(self.destino), [])

    def test_detecta_edicion_manual_y_truncado(self):
        (self.destino / "atlas.json").write_bytes(b"{}")
        self.assertTrue(any("atlas.json" in e for e in L.verificar_huellas(self.destino)))
        (self.destino / "ATLAS.yaml.gz").write_bytes(b"\x1f\x8b")
        self.assertTrue(any("ATLAS.yaml.gz" in e for e in L.verificar_huellas(self.destino)))


class SinRedTest(unittest.TestCase):
    def test_comprobar_sin_red_conserva_la_local(self):
        with mock.patch.object(K, "_publicaciones", side_effect=urllib.error.URLError("sin red")):
            self.assertEqual(K.main(["comprobar"]), 0)

    def test_comprobar_senala_una_publicacion_mas_nueva(self):
        with mock.patch.object(K, "_publicaciones",
                               return_value=[{"etiqueta": "v2999.01", "fecha": "2999-01-01"}]):
            self.assertEqual(K.main(["comprobar", "--fallar-si-hay-novedad"]), 2)


class BaseRealTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = L.BaseATLAS.cargar()

    def test_integridad_de_la_instantanea_versionada(self):
        self.assertEqual(K.errores_de_instantanea(), [])
        self.assertEqual(self.base.procedencia["conteos"], L.conteos(self.base.datos))
        self.assertEqual(self.base.procedencia["version"], self.base.version)

    def test_todas_las_tacticas_tecnicas_y_mitigaciones_tienen_traduccion(self):
        nombres = L.cargar_pedagogico("traducciones-es.json")["nombres"]
        for coleccion in ("tacticas", "tecnicas", "mitigaciones"):
            faltan = [i for i in self.base.datos[coleccion] if i not in nombres]
            self.assertEqual(faltan, [], coleccion)

    def test_relaciones_educativas_y_citas_del_repositorio(self):
        self.assertEqual(K.errores_pedagogicos(self.base), [])
        self.assertEqual(K.referencias_invalidas(self.base), [])

    def test_busqueda_en_espanol_e_id_inventado(self):
        ids = [r["id"] for r in self.base.buscar(
            "inyeccion de prompts", L.cargar_pedagogico("traducciones-es.json")["nombres"])]
        self.assertIn("AML.T0051", ids)
        self.assertFalse(self.base.existe("AML.T9999"))
        with self.assertRaises(KeyError):
            self.base.obtener("AML.T9999")

    def test_cada_prueba_declarada_por_un_laboratorio_existe(self):
        for laboratorio, decl in K.declaraciones_de_laboratorio():
            pruebas = "".join(p.read_text(encoding="utf-8")
                              for p in (L.RAIZ / "labs" / laboratorio / "tests").glob("test_*.py"))
            for campo in ("tecnicas", "mitigaciones"):
                for ident, nombre in decl[campo].items():
                    self.assertIn(f"def {nombre}(", pruebas, f"{laboratorio}: {ident}")

    def test_los_retirados_no_siguen_vigentes(self):
        ruta = L.HISTORIAL / "retirados.json"
        for ident, reg in json.loads(ruta.read_text(encoding="utf-8"))["retirados"].items():
            self.assertFalse(self.base.existe(ident), ident)
            if reg["reemplazo"]:
                self.assertTrue(self.base.existe(reg["reemplazo"]), reg["reemplazo"])


if __name__ == "__main__":
    unittest.main()
