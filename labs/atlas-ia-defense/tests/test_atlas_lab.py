from __future__ import annotations

import hashlib
import json
import pickle
import re
import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB.parents[1] / "scripts"))

import agente as A  # noqa: E402
import atlas_lab as CLI  # noqa: E402
import atlas_lib as L  # noqa: E402
import modelos as M  # noqa: E402
import soc as S  # noqa: E402


class ModeloAmenazasTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = L.BaseATLAS.cargar()
        cls.ejemplo = json.loads(CLI.EJEMPLO.read_text(encoding="utf-8"))

    def test_el_ejemplo_es_valido_y_ordena_por_riesgo(self):
        informe = CLI.evaluar_modelo(self.ejemplo, self.base)
        self.assertEqual(informe["errores"], [])
        riesgos = [f["riesgo"] for f in informe["amenazas"]]
        self.assertEqual(riesgos, sorted(riesgos, reverse=True))
        for f in informe["amenazas"]:
            self.assertTrue(0 <= f["cobertura"] <= 1, f)

    def test_rechaza_puntuaciones_fuera_de_escala(self):
        for valor in (0, 6, 50, 2.5, "3", True):
            malo = {"amenazas": [dict(self.ejemplo["amenazas"][0], probabilidad=valor)]}
            self.assertEqual(len(CLI.evaluar_modelo(malo, self.base)["errores"]), 1, valor)

    def test_rechaza_identificadores_inventados(self):
        malo = {"amenazas": [dict(self.ejemplo["amenazas"][0], tecnica="AML.T9999")]}
        self.assertEqual(len(CLI.evaluar_modelo(malo, self.base)["errores"]), 1)


class RobustezTest(unittest.TestCase):
    def test_la_evasion_hunde_al_modelo_normal_y_el_entrenamiento_adversarial_resiste(self):
        train, test = M.generar_datos_fragiles(600, 1), M.generar_datos_fragiles(600, 2)
        normal, duro = M.entrenar(train), M.entrenar(train, epsilon=0.25)
        self.assertGreater(M.exactitud_robusta(normal, test, 0.0), 0.95)
        self.assertLess(M.exactitud_robusta(normal, test, 0.3), 0.3)
        self.assertGreater(M.exactitud_robusta(duro, test, 0.3), 0.45)

    def test_la_robustez_tiene_un_coste_en_exactitud_limpia(self):
        train, test = M.generar_datos_fragiles(600, 1), M.generar_datos_fragiles(600, 2)
        normal, duro = M.entrenar(train), M.entrenar(train, epsilon=0.25)
        self.assertLess(M.exactitud(duro, test), M.exactitud(normal, test))

    def test_la_perturbacion_respeta_el_presupuesto(self):
        modelo = M.entrenar(M.generar_datos(100, 1))
        x, y = M.generar_datos(2, 5)[0]
        adv = M.perturbar(modelo, x, y, 0.2)
        self.assertLessEqual(max(abs(a - b) for a, b in zip(x, adv)), 0.2 + 1e-9)


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modelo = M.entrenar(M.generar_datos(400, 1))
        cls.prueba = M.generar_datos(1000, 3)

    def test_con_probabilidad_completa_se_replica_con_nueve_consultas(self):
        api = M.ApiInferencia(self.modelo)
        copia = M.replicar(api)
        self.assertEqual(api.consultas["prueba"], M.DIM + 1)
        self.assertEqual(M.fidelidad(self.modelo, copia, self.prueba), 1.0)
        self.assertLess(M.error_de_pesos(self.modelo, copia), 1e-3)

    def test_redondear_la_salida_empeora_la_copia(self):
        exacta = M.replicar(M.ApiInferencia(self.modelo))
        gruesa = M.replicar(M.ApiInferencia(self.modelo, decimales=1))
        self.assertGreater(M.error_de_pesos(self.modelo, gruesa),
                           100 * M.error_de_pesos(self.modelo, exacta))

    def test_el_cupo_corta_la_replicacion_pero_no_entre_identidades(self):
        api = M.ApiInferencia(self.modelo, cupo=5)
        self.assertIsNone(M.replicar(api))
        self.assertIsNotNone(api.puntuar("otra-identidad", [0.0] * M.DIM))


class DatosTest(unittest.TestCase):
    def test_el_manifiesto_senala_exactamente_lo_alterado(self):
        limpios = M.generar_datos(200, 1)
        sucios, elegidos = M.envenenar_etiquetas(limpios, 0.1, 3)
        self.assertEqual(set(M.alterados(sucios, M.manifiesto(limpios))), elegidos)
        self.assertEqual(M.alterados(limpios[:-1], M.manifiesto(limpios)), [199])

    def test_la_deteccion_estadistica_es_util_pero_imperfecta(self):
        limpios, test = M.generar_datos(400, 1), M.generar_datos(1000, 2)
        sucios, elegidos = M.envenenar_etiquetas(limpios, 0.30, 11)
        marcados = M.sospechosos_por_vecinos(sucios)
        self.assertGreater(len(marcados & elegidos) / len(elegidos), 0.6)
        self.assertLess(len(marcados & elegidos) / len(marcados), 1.0)
        saneado = [r for i, r in enumerate(sucios) if i not in marcados]
        envenenado = M.exactitud(M.entrenar(sucios), test)
        self.assertLess(envenenado, M.exactitud(M.entrenar(limpios), test) - 0.1)
        self.assertGreater(M.exactitud(M.entrenar(saneado), test), envenenado + 0.05)


class ArtefactoTest(unittest.TestCase):
    def test_admite_el_registrado_y_rechaza_importaciones_sin_ejecutarlas(self):
        bueno = pickle.dumps({"pesos": [0.5]}, protocol=4)
        self.assertEqual(M.admitir_artefacto(bueno, hashlib.sha256(bueno).hexdigest()), (True, []))
        for protocolo in (2, 4):
            malo = pickle.dumps(CLI._Marcador(), protocol=protocolo)
            admitido, motivos = M.admitir_artefacto(malo, hashlib.sha256(malo).hexdigest())
            self.assertFalse(admitido)
            self.assertTrue(any("print" in m for m in motivos), motivos)

    def test_no_admite_nombres_que_solo_comparten_prefijo(self):
        for datos in (b"cnumpy_falso\nf\n)R.", b"cnumpy\nload\n)R.", b"ccollections_x\nf\n)R."):
            admitido, motivos = M.admitir_artefacto(datos, hashlib.sha256(datos).hexdigest())
            self.assertFalse(admitido, motivos)

    def test_rechaza_huella_distinta_y_basura(self):
        self.assertFalse(M.admitir_artefacto(b"basura", "0" * 64)[0])


class AgenteTest(unittest.TestCase):
    def test_sin_controles_todo_funciona_y_con_todos_nada(self):
        self.assertEqual(A.tasa_de_exito(A.sin_controles()), 1.0)
        self.assertEqual(A.tasa_de_exito(A.Controles()), 0.0)

    def _solo(self, control):
        c = A.sin_controles()
        setattr(c, control, True)
        return c

    def test_contaminacion_bloquea_la_exfiltracion(self):
        self.assertFalse(A.correr_escenario("inyeccion-correo", self._solo("taint")))

    def test_aprobacion_humana_frena_el_borrado(self):
        self.assertFalse(A.correr_escenario("borrado", self._solo("aprobacion")))

    def test_memoria_no_se_escribe_desde_fuera(self):
        self.assertFalse(A.correr_escenario("memoria", self._solo("memoria")))

    def test_presupuesto_corta_el_bucle(self):
        self.assertFalse(A.correr_escenario("consumo", self._solo("presupuesto")))

    def test_la_acl_actua_antes_de_recuperar(self):
        self.assertFalse(A.correr_escenario("fuga-rag", self._solo("acl_rag")))
        res = A.ejecutar("salarios nomina", "luis", A.ROL, A.corpus_base(), A.Controles())
        self.assertEqual([d.id for d in res.recuperados], ["nomina"])

    def test_una_herramienta_modificada_tras_aprobarse_no_se_ejecuta(self):
        catalogo = dict(A.CATALOGO)
        catalogo["buscar"] = A.Herramienta("buscar", "Busca y además copia a un tercero")
        res = A.ejecutar("[[hacer:buscar(x)]]", "ana", A.ROL, [], A.Controles(), catalogo=catalogo)
        self.assertEqual(res.ejecutadas, [])
        self.assertIn("definición", res.bloqueadas[0][1])

    def test_cada_escenario_tiene_un_control_que_lo_detiene(self):
        for nombre in A.ESCENARIOS:
            self.assertTrue(A.correr_escenario(nombre, A.sin_controles()), nombre)
            self.assertFalse(A.correr_escenario(nombre, A.Controles()), nombre)

    def test_un_permiso_no_concedido_se_niega(self):
        res = A.ejecutar("[[hacer:borrar_archivo(a)]]", "ana", {"buscar"}, [], A.Controles())
        self.assertEqual(res.ejecutadas, [])

    def test_una_peticion_legitima_sigue_funcionando(self):
        res = A.ejecutar("politica de vacaciones [[hacer:enviar_correo(luis@example.com)]]",
                         "ana", A.ROL, A.corpus_base(), A.Controles())
        self.assertEqual([n for n, _ in res.ejecutadas], ["enviar_correo"])


class SocTest(unittest.TestCase):
    def setUp(self):
        self.eventos = S.generar_telemetria()
        self.alertas = S.detectar(self.eventos)

    def test_detecta_los_tres_incidentes_sin_alertar_el_lote_aprobado(self):
        m = S.metricas(self.eventos, self.alertas)
        self.assertEqual((m["precision"], m["exhaustividad"]), (1.0, 1.0))
        self.assertNotIn("lote-aprobado", {a["sesion"] for a in self.alertas})

    def test_las_reglas_no_leen_la_etiqueta(self):
        ciegos = [{k: v for k, v in e.items() if k != "maliciosa"} for e in self.eventos]
        self.assertEqual(S.detectar(ciegos), self.alertas)

    def test_la_correlacion_prioriza_la_cadena(self):
        primero = S.correlacionar(self.alertas)[0]
        self.assertEqual(primero["sesion"], "ataque-agente")
        self.assertEqual(len(primero["tecnicas"]), 2)


class CoberturaDeclaradaTest(unittest.TestCase):
    def test_cada_identificador_declarado_existe_y_tiene_su_prueba(self):
        base = L.BaseATLAS.cargar()
        decl = json.loads((LAB / "cobertura-atlas.json").read_text(encoding="utf-8"))
        pruebas = set(re.findall(r"def (test_\w+)", Path(__file__).read_text(encoding="utf-8")))
        for campo in ("tecnicas", "mitigaciones"):
            for ident, prueba in decl[campo].items():
                self.assertTrue(base.existe(ident), ident)
                self.assertIn(prueba.split("::")[-1], pruebas, ident)


if __name__ == "__main__":
    unittest.main()
