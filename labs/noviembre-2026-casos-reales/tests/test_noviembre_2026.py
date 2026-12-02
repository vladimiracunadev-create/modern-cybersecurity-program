"""Pruebas del laboratorio «Noviembre de 2026: casos reales».

    python -m unittest discover -s labs/noviembre-2026-casos-reales/tests -v
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RAIZ = LAB.parents[1]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(RAIZ / "scripts"))

import cadena_frio as F  # noqa: E402
import cadena_suministro as S  # noqa: E402
import cve_inventario as C  # noqa: E402
import identidad as D  # noqa: E402
import interpretes as I  # noqa: E402
import reales as R  # noqa: E402
import triaje as T  # noqa: E402
import verificacion as V  # noqa: E402

DATOS = RAIZ / "knowledge" / "cve" / "2026-11"
FRASE = "una frase larga de prueba"


class HerramientaMCP(unittest.TestCase):
    def test_comillas_dobles_no_protegen(self):
        for malo in ("$(id)", "`id`", 'x"; id; "'):
            self.assertTrue(I.peligros_en_linea(I.linea_vulnerable(malo, FRASE)), malo)

    def test_valor_normal_no_marca_nada(self):
        self.assertEqual(I.peligros_en_linea(I.linea_vulnerable("portatil de ana", FRASE)), [])

    def test_comillas_simples_si_son_literales(self):
        self.assertEqual(I.peligros_en_linea("echo '$(id); x'"), [])

    def test_argv_rechaza_el_comentario_hostil(self):
        for malo in ("$(id)", "-oProxy=x", 'a"b', "", "x;y"):
            self.assertIsNone(I.argv_seguro(malo, FRASE)[0], repr(malo))

    def test_argv_conserva_la_frase_literal(self):
        argv, _ = I.argv_seguro("equipo-1", "$(no se interpreta) ;|&")
        self.assertEqual(argv[-1], "$(no se interpreta) ;|&")


class Despachador(unittest.TestCase):
    def test_vulnerable_alcanza_el_manejador_administrativo(self):
        self.assertEqual(I.despachar_vulnerable("api+estado")[0], "api")

    def test_seguro_lo_rechaza_y_no_rompe_lo_legitimo(self):
        self.assertIsNone(I.despachar_seguro("api+estado"))
        self.assertEqual(I.despachar_seguro("conferencia+sala1"), ("conferencia", "sala1"))
        self.assertEqual(I.despachar_seguro("1001"), ("sip", "1001"))


class OrigenDeRed(unittest.TestCase):
    def test_proxy_en_el_mismo_host_convierte_a_todos_en_admin(self):
        self.assertEqual(D.usuario_vulnerable("127.0.0.1", {}, None), "admin")

    def test_cabecera_falsificada(self):
        self.assertEqual(D.usuario_vulnerable("198.51.100.7", {"x-real-ip": "127.0.0.1"}, None), "admin")

    def test_seguro_exige_credencial(self):
        self.assertIsNone(D.usuario_seguro("127.0.0.1", {}, None))
        self.assertEqual(D.usuario_seguro("198.51.100.7", {}, "tok-7f3a9c"), "ana")

    def test_cabecera_solo_desde_proxy_declarado(self):
        proxies = frozenset({"10.0.0.2"})
        h = {"x-real-ip": "127.0.0.1"}
        self.assertEqual(D.ip_del_cliente("198.51.100.7", h, proxies), "198.51.100.7")
        self.assertEqual(D.ip_del_cliente("10.0.0.2", {"x-real-ip": "198.51.100.9"}, proxies), "198.51.100.9")


class ConfusionDeTipo(unittest.TestCase):
    def test_objeto_vacio_autentica_como_el_primero(self):
        self.assertEqual(D.autenticar_vulnerable("j:{}"), "administrador")

    def test_seguro_exige_cadena(self):
        for malo in ("j:{}", "j:[]", "j:null", "j:1", "j:{", "", "desconocido"):
            self.assertIsNone(D.autenticar_seguro(malo), malo)
        self.assertEqual(D.autenticar_seguro("44aa-visor"), "visor")


class Canonicalizacion(unittest.TestCase):
    def test_prefijo_salta_la_regla(self):
        self.assertIsNone(D.autorizar_vulnerable("WFS", "CreateStoredQuery", "anonimo"))
        self.assertEqual(D.autorizar_vulnerable("x/WFS", "CreateStoredQuery", "anonimo"), "WFS.CreateStoredQuery")

    def test_seguro(self):
        self.assertIsNone(D.autorizar_seguro("x/WFS", "CreateStoredQuery", "anonimo"))
        self.assertIsNone(D.autorizar_seguro("WFS", "OperacionSinRegla", "admin"))
        self.assertEqual(D.autorizar_seguro("x/wfs", "GetCapabilities", "anonimo"), "WFS.GetCapabilities")


class Aleatoriedad(unittest.TestCase):
    def test_con_624_salidas_se_falsifica(self):
        for semilla in (1, 2026, 99):
            s = D.ServidorConPrngDebil(semilla)
            self.assertTrue(s.valida("admin", D.falsificar_firma(s.ids_publicos, "admin")))

    def test_con_csprng_no(self):
        s = D.ServidorSeguro()
        self.assertFalse(s.valida("admin", D.falsificar_firma(s.ids_publicos, "admin")))

    def test_exige_624(self):
        with self.assertRaises(ValueError):
            D.clonar_generador([1, 2, 3])


class GanchosPth(unittest.TestCase):
    def test_distingue_indicador_revision_y_rutas_normales(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "rutas.pth").write_text("/opt/mis-modulos\n", encoding="utf-8")
            (base / "herramienta.pth").write_text("import sys; sys.MARCA_DEMO = 1\n", encoding="utf-8")
            (base / "af_runtime_diag.pth").write_text("import sys\n", encoding="utf-8")
            h = {x["archivo"]: x["nivel"] for x in S.auditar_pth(base)}
        self.assertEqual(h, {"af_runtime_diag.pth": "indicador-publicado", "herramienta.pth": "revisar"})

    def test_versiones_retiradas(self):
        self.assertEqual(S.dependencias_retiradas(["agent_framework==1.26.2", "agent-framework==1.26.0",
                                                   "agent-framework>=1.26"]), ["agent_framework==1.26.2"])


class SecuestroDeRepositorios(unittest.TestCase):
    def setUp(self):
        self.ev = S.generar()
        self.al = S.detectar(self.ev)

    def test_el_indicador_textual_tiene_falsos_positivos(self):
        self.assertGreater(S.medir(self.ev, self.al, "R1-indicador")["falsos"], 0)

    def test_el_comportamiento_no(self):
        m = S.medir(self.ev, self.al, "R2-ida-y-vuelta")
        self.assertEqual((m["verdaderos"], m["falsos"]), (3, 0))

    def test_robusto_a_semillas(self):
        for s in range(1, 6):
            ev = S.generar(s)
            self.assertEqual(S.medir(ev, S.detectar(ev), "R2-ida-y-vuelta")["verdaderos"], 3)

    def test_cambiar_nombres_ciega_el_indicador_pero_no_el_comportamiento(self):
        otro = [S.Evento(e.minuto, e.tipo, e.actor, "feature/x" if e.malicioso else e.rama,
                         "docs: nota" if e.malicioso else e.mensaje, e.toca_workflows, e.malicioso)
                for e in self.ev]
        al = S.detectar(otro)
        self.assertEqual(S.medir(otro, al, "R1-indicador")["verdaderos"], 0)
        self.assertEqual(S.medir(otro, al, "R2-ida-y-vuelta")["verdaderos"], 3)


class VerificacionDeCorreccion(unittest.TestCase):
    def test_el_parche_parcial_pasa_el_caso_reportado(self):
        caido = V.Sitio(True, True, True, False, False)  # base inaccesible: el caso que "se reportó"
        self.assertTrue(V.permite_v0(caido))
        self.assertFalse(V.permite_v1(caido))

    def test_pero_falla_el_estado_incompleto(self):
        incompleto = V.Sitio(False, True, True, True, False)
        self.assertTrue(V.permite_v1(incompleto))
        self.assertFalse(V.permite_v2(incompleto))

    def test_invariante_en_todos_los_estados(self):
        self.assertGreater(len(V.violaciones(V.permite_v1)), 0)
        self.assertEqual(V.violaciones(V.permite_v2), [])
        self.assertTrue(V.instalacion_legitima_posible(V.permite_v2))


class CadenaDeFrio(unittest.TestCase):
    def test_cuatro_reglas_solo_en_la_camara_manipulada(self):
        al = F.detectar(F.generar())
        self.assertEqual({a[0] for a in al}, {"consigna-fuera-de-rango", "origen-no-autorizado",
                                              "exceso-de-desescarches", "perdida-de-visibilidad"})
        self.assertEqual({a[1] for a in al}, {"camara-2"})


class Triaje(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.filas = {f["cve"]: f for f in T.filas()}

    def test_tres_fechas(self):
        res = T.octubre.resumen(list(self.filas.values()))
        self.assertEqual(res["total"], 44)
        self.assertEqual(res["por_categoria"], {"publicado-en-el-mes": 30, "publicado-antes-del-mes": 14})
        self.assertEqual(res["kev_antes_que_el_registro"],
                         ["CVE-2026-132165", "CVE-2026-120705", "CVE-2026-129243"])

    def test_cifras_citadas_en_las_clases(self):
        self.assertEqual(sum(f["cvss_max"] < 7 for f in self.filas.values()), 8)
        self.assertEqual(sum(f["epss"] < 0.05 for f in self.filas.values()), 20)

    def test_exposicion_cambia_el_plazo(self):
        interno = {f["cve"]: f for f in T.filas(expuesto=False)}
        self.assertNotEqual({c: f["plazo_bod"] for c, f in interno.items()},
                            {c: f["plazo_bod"] for c, f in self.filas.items()})


class ComportamientoReal(unittest.TestCase):
    def test_el_shell_sustituye_dentro_de_comillas_dobles(self):
        salida = R.con_shell()
        if salida is None:
            self.skipTest("sin shell POSIX")
        self.assertEqual(salida, "equipo-EJECUTADO")
        self.assertIn("sustitucion", I.peligros_en_linea(f'printf %s "{R.DATO}"'))  # el modelo coincide

    def test_sin_shell_el_dato_llega_literal(self):
        self.assertEqual(R.sin_shell(), R.DATO)

    def test_pth_ejecuta_al_registrar_la_carpeta(self):
        self.assertEqual(R.pth_se_ejecuta(), "PTH-EJECUTADO")

    def test_xinclude_no_necesita_doctype(self):
        self.assertNotIn("DATO-INTERNO", R.xinclude(False))
        self.assertIn("DATO-INTERNO", R.xinclude(True))


class ContrasteDeFechas(unittest.TestCase):
    def test_cruce_en_los_dos_sentidos(self):
        filas = [{"cve": "CVE-2026-1000", "publicado": "2026-11-02", "estado_nvd": "Analyzed"},
                 {"cve": "CVE-2026-1001", "publicado": "2026-11-01", "estado_nvd": "Received"},
                 {"cve": "CVE-2026-1002", "publicado": "2026-11-03", "estado_nvd": "Rejected"}]
        oficiales = [("CVE-2026-1000", "PUBLISHED", "2026-11-02"), ("CVE-2026-1001", "PUBLISHED", "2026-10-31"),
                     ("CVE-2026-1003", "PUBLISHED", "2026-11-30"), ("CVE-2025-1", "PUBLISHED", "2025-01-01")]
        resumen, difs = C.cruzar(filas, oficiales, "2026-11")
        self.assertEqual((resumen["en_ambos"], resumen["mismo_dia"]), (1, 1))
        self.assertEqual({d["cve"]: d["motivo"] for d in difs},
                         {"CVE-2026-1001": "fecha-cna-fuera-del-mes", "CVE-2026-1003": "nvd-lo-fecha-fuera-del-mes"})

    def test_resultado_guardado_es_coherente(self):
        r = json.loads((DATOS / "contraste-cvelist.json").read_text(encoding="utf-8"))
        solo_registro = r["por_motivo"].get("nvd-lo-fecha-fuera-del-mes", 0)
        solo_nvd = r["por_motivo"].get("fecha-cna-fuera-del-mes", 0)
        self.assertEqual(r["publicados_en_el_mes_segun_registro"], r["en_ambos"] + solo_registro)
        self.assertEqual(r["publicados_en_el_mes_segun_nvd"], r["en_ambos"] + solo_nvd)


class Trazabilidad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapa = json.loads((DATOS / "mapa-curricular.json").read_text(encoding="utf-8"))
        cls.inc = json.loads((DATOS / "incidentes.json").read_text(encoding="utf-8"))
        cls.snap = json.loads((DATOS / "instantanea.json").read_text(encoding="utf-8"))

    def _clase(self, n):
        return list((RAIZ / "classes").glob(f"*/{n:03d}-*/README.md"))

    def test_inventario_integro(self):
        self.assertEqual(C.verificar("2026-11"), [])

    def test_mapa_cubre_los_44_de_kev(self):
        kev = {c["cve"] for c in self.snap["cves"] if c.get("kev")}
        self.assertEqual(len(kev), 44)
        self.assertLessEqual(kev, {c["cve"] for c in self.mapa["casos"]})

    def test_cwe_del_mapa_coincide(self):
        por_cve = {c["cve"]: c for c in self.snap["cves"]}
        for c in self.mapa["casos"]:
            self.assertEqual(c["cwe_registro"], por_cve[c["cve"]]["registro"]["cwe_registro"], c["cve"])

    def test_incidentes_trazables(self):
        for i in self.inc["incidentes"]:
            self.assertTrue(i["id"].startswith("INC-2026-11-"), i["id"])
            self.assertTrue(i["fuentes"] and i["incertidumbre"], i["id"])
            self.assertIn(i["estado"], {"documentado", "pendiente-de-validacion"}, i["id"])
            if i["estado"] == "pendiente-de-validacion":
                self.assertEqual(i["clases"], [], i["id"])
            for n in i["clases"]:
                self.assertEqual(len(self._clase(n)), 1, f"{i['id']}: clase {n}")


if __name__ == "__main__":
    unittest.main()
