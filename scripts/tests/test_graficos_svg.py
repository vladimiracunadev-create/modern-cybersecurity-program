"""Pruebas de la biblioteca de gráficos SVG."""
import json
import re
import unittest
import xml.etree.ElementTree as ET  # nosec B405 - solo parsea SVG generados por el propio repo

from scripts import graficos_svg as g

BASE = {"titulo": "Título", "descripcion": "Descripción"}


class GraficosTests(unittest.TestCase):
    def test_every_spec_renders_valid_accessible_svg_of_fixed_width(self):
        specs = sorted(g.FUENTES.glob("*.json"))
        self.assertTrue(specs)
        for ruta in specs:
            with self.subTest(ruta.name):
                raiz = ET.fromstring(g.render(json.loads(ruta.read_text(encoding="utf-8"))))  # nosec B314
                self.assertEqual(raiz.get("width"), str(g.ANCHO))
                etiquetas = {hijo.tag.rsplit("}", 1)[1] for hijo in raiz}
                self.assertTrue({"title", "desc"} <= etiquetas)

    def test_text_is_escaped(self):
        svg = g.render({**BASE, "tipo": "flujo", "pasos": [{"titulo": "<script>", "texto": "a & b"}]})
        self.assertNotIn("<script>", svg)
        ET.fromstring(svg)  # nosec B314

    def test_invalid_specs_are_rejected(self):
        for spec in (
            {**BASE, "tipo": "tarta"},
            {"tipo": "flujo", "titulo": "sin descripción", "pasos": []},
            {**BASE, "tipo": "barras", "max": 10, "barras": [{"etiqueta": "x", "valor": 11}]},
            {**BASE, "tipo": "tabla", "columnas": ["a", "b"], "filas": [["solo una"]]},
        ):
            with self.subTest(spec["tipo"]), self.assertRaises(g.ErrorGrafico):
                g.render(spec)

    def test_arrow_through_a_box_is_rejected(self):
        nodos = [{"id": i, "fila": n, "col": 0, "titulo": i} for n, i in enumerate("abc")]
        with self.assertRaisesRegex(g.ErrorGrafico, "cruza la caja b"):
            g.render({**BASE, "tipo": "grafo", "columnas": 1, "nodos": nodos, "aristas": [["a", "c"]]})
        g.render({**BASE, "tipo": "grafo", "columnas": 1, "nodos": nodos,
                  "aristas": [{"de": "a", "a": "c", "lado": "izq"}, {"de": "c", "a": "a", "punteada": True}]})

    def test_every_graphic_is_referenced_by_some_document(self):
        textos = "".join(p.read_text(encoding="utf-8") for p in g.RAIZ.glob("**/*.md")
                         if "node_modules" not in p.parts and "site" not in p.parts)
        for svg in g.GRAFICOS.glob("*.svg"):
            self.assertIn(f"assets/graficos/{svg.name}", textos, svg.name)

    def test_image_line_becomes_cached_block_and_other_images_stay(self):
        nombre = next(iter(sorted(g.GRAFICOS.glob("*.svg")))).name
        md = f"![gráfico](../../assets/graficos/{nombre})\n\n![foto](../../assets/otra.png)\n"
        salida = g.como_bloques(md)
        self.assertRegex(salida, rf"```mermaid\n%% grafico assets/graficos/{re.escape(nombre)} [0-9a-f]{{12}}\n```")
        self.assertIn("![foto](../../assets/otra.png)", salida)


if __name__ == "__main__":
    unittest.main()
