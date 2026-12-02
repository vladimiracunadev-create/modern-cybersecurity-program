"""Pruebas sin red de las detecciones de noviembre de 2026.

    python -m unittest discover -s labs/blue-team-soc/tests -v
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

import noviembre as N  # noqa: E402


class Detecciones(unittest.TestCase):
    def setUp(self):
        self.ev = N.generar()
        self.malos = {e["_id"] for e in self.ev if e["etiqueta"]["maliciosa"]}

    def test_sin_falsos_positivos(self):
        for nombre, regla in N.REGLAS.items():
            m = N.medir(self.ev, regla(self.ev))
            self.assertEqual(m["falsos"], 0, nombre)
            self.assertGreater(m["verdaderos"], 0, nombre)

    def test_entre_todas_cubren_todo_lo_malicioso(self):
        vistos = set().union(*(r(self.ev) for r in N.REGLAS.values()))
        self.assertEqual(vistos, self.malos)

    def test_sin_afinar_hay_un_falso_positivo(self):
        self.assertEqual(N.medir(self.ev, N.regla_shell(self.ev, afinada=False))["falsos"], 1)

    def test_las_reglas_no_leen_la_etiqueta(self):
        sin = [{k: v for k, v in e.items() if k != "etiqueta"} for e in self.ev]
        for nombre, regla in N.REGLAS.items():
            self.assertEqual(regla(sin), regla(self.ev), nombre)
        self.assertNotIn("etiqueta", json.dumps(N.CONSULTAS))

    def test_datos_exportados_al_dia(self):
        datos = LAB / "datos"
        self.assertEqual((datos / "eventos-noviembre.ndjson").read_text(encoding="utf-8").splitlines(),
                         N.ndjson(self.ev).splitlines())
        self.assertEqual(json.loads((datos / "consultas-noviembre.json").read_text(encoding="utf-8")), N.CONSULTAS)

    def test_cada_regla_tiene_su_consulta(self):
        self.assertEqual(set(N.REGLAS), set(N.CONSULTAS))


if __name__ == "__main__":
    unittest.main()
