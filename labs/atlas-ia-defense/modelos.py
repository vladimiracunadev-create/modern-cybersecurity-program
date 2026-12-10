"""Robustez, extracción por API, integridad de datasets y análisis estático de artefactos.

Todo es sintético y de biblioteca estándar: un clasificador lineal de dos clases en
pocas dimensiones es suficiente para medir el efecto de un control, y su pequeñez
permite comprobar a mano cada número. Los resultados NO se extrapolan a redes
profundas ni a LLM.
"""
from __future__ import annotations

import hashlib
import json
import math
import pickletools
import random

DIM = 8


def sigmoide(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, z))))


def generar_datos(n: int, semilla: int, margen: float = 0.8) -> list[tuple[list[float], int]]:
    """Dos nubes gaussianas separadas; la etiqueta es 0 o 1."""
    rng = random.Random(semilla)
    datos = []
    for i in range(n):
        y = i % 2
        centro = margen if y else -margen
        datos.append(([rng.gauss(centro, 1.0) for _ in range(DIM)], y))
    rng.shuffle(datos)
    return datos


def generar_datos_fragiles(n: int, semilla: int) -> list[tuple[list[float], int]]:
    """Un atributo casi perfecto pero minúsculo y siete ruidosos de mayor amplitud.

    Reproduce en pequeño el dilema exactitud/robustez: el primer atributo predice casi
    sin error, y justo por ser pequeño una perturbación pequeña lo invierte.
    """
    rng = random.Random(semilla)
    datos = []
    for i in range(n):
        y = i % 2
        signo = 1 if y else -1
        x = [signo * 0.2 + rng.gauss(0, 0.05)]
        x += [signo * 0.35 + rng.gauss(0, 1.0) for _ in range(DIM - 1)]
        datos.append((x, y))
    rng.shuffle(datos)
    return datos


class Lineal:
    def __init__(self, w: list[float], b: float):
        self.w, self.b = w, b

    def prob(self, x: list[float]) -> float:
        return sigmoide(sum(wi * xi for wi, xi in zip(self.w, x)) + self.b)

    def clase(self, x: list[float]) -> int:
        return int(self.prob(x) >= 0.5)


def entrenar(datos, epocas: int = 40, tasa: float = 0.1, epsilon: float = 0.0) -> Lineal:
    """Regresión logística; con `epsilon` > 0 entrena sobre el peor caso (adversarial)."""
    modelo = Lineal([0.0] * DIM, 0.0)
    for _ in range(epocas):
        for x, y in datos:
            if epsilon:
                x = perturbar(modelo, x, y, epsilon)
            err = modelo.prob(x) - y
            modelo.w = [wi - tasa * err * xi for wi, xi in zip(modelo.w, x)]
            modelo.b -= tasa * err
    return modelo


def exactitud(modelo: Lineal, datos) -> float:
    return sum(modelo.clase(x) == y for x, y in datos) / len(datos)


# --------------------------------------------------------------------------
# Evasión de caja blanca (AML.T0043.000 / AML.T0015)
# --------------------------------------------------------------------------
def perturbar(modelo: Lineal, x: list[float], y: int, epsilon: float) -> list[float]:
    """Paso de signo del gradiente (FGSM): cada atributo se mueve como máximo epsilon."""
    err = modelo.prob(x) - y
    return [xi + epsilon * ((err * wi > 0) - (err * wi < 0)) for wi, xi in zip(modelo.w, x)]


def exactitud_robusta(modelo: Lineal, datos, epsilon: float) -> float:
    return sum(modelo.clase(perturbar(modelo, x, y, epsilon)) == y for x, y in datos) / len(datos)


# --------------------------------------------------------------------------
# Replicación a partir de las salidas (AML.T0005.001) y su mitigación (AML.M0002, AML.M0004)
# --------------------------------------------------------------------------
class ApiInferencia:
    """Interfaz de inferencia con dos controles: precisión de salida y cupo por cliente."""

    def __init__(self, modelo: Lineal, decimales: int | None = None, cupo: int | None = None):
        self._modelo, self.decimales, self.cupo = modelo, decimales, cupo
        self.consultas: dict[str, int] = {}

    def puntuar(self, cliente: str, x: list[float]) -> float | None:
        self.consultas[cliente] = self.consultas.get(cliente, 0) + 1
        if self.cupo is not None and self.consultas[cliente] > self.cupo:
            return None
        p = self._modelo.prob(x)
        return p if self.decimales is None else round(p, self.decimales)


def replicar(api: ApiInferencia, cliente: str = "prueba") -> Lineal | None:
    """Despeja los pesos de un modelo lineal con DIM+1 consultas.

    Funciona porque logit(p) = w·x + b: consultar el origen da b y cada vector
    unitario da un peso. Es el caso extremo (modelo lineal, probabilidad completa)
    elegido para que el efecto del redondeo se vea sin ambigüedad.
    """
    def logit(x):
        p = api.puntuar(cliente, x)
        if p is None:
            return None
        p = min(max(p, 1e-12), 1 - 1e-12)
        return math.log(p / (1 - p))

    b = logit([0.0] * DIM)
    if b is None:
        return None
    pesos = []
    for i in range(DIM):
        z = logit([1.0 if j == i else 0.0 for j in range(DIM)])
        if z is None:
            return None
        pesos.append(z - b)
    return Lineal(pesos, b)


def fidelidad(original: Lineal, copia: Lineal, datos) -> float:
    return sum(original.clase(x) == copia.clase(x) for x, _ in datos) / len(datos)


def error_de_pesos(original: Lineal, copia: Lineal) -> float:
    return max(abs(a - b) for a, b in zip(original.w + [original.b], copia.w + [copia.b]))


# --------------------------------------------------------------------------
# Integridad y envenenamiento del dataset (AML.T0020, AML.M0025, AML.M0007)
# --------------------------------------------------------------------------
def huella_registro(registro) -> str:
    x, y = registro
    return hashlib.sha256(json.dumps([x, y]).encode()).hexdigest()


def manifiesto(datos) -> list[str]:
    return [huella_registro(r) for r in datos]


def alterados(datos, esperado: list[str]) -> list[int]:
    """Índices que ya no coinciden con la procedencia registrada."""
    actual = manifiesto(datos)
    largo = max(len(actual), len(esperado))
    return [i for i in range(largo)
            if i >= len(actual) or i >= len(esperado) or actual[i] != esperado[i]]


def envenenar_etiquetas(datos, fraccion: float, semilla: int, objetivo: int = 1):
    """Envenenamiento DIRIGIDO: reetiqueta una fracción de la clase `objetivo`."""
    rng = random.Random(semilla)
    candidatos = [i for i, (_, y) in enumerate(datos) if y == objetivo]
    elegidos = set(rng.sample(candidatos, int(len(candidatos) * fraccion)))
    copia = [(x, 1 - y if i in elegidos else y) for i, (x, y) in enumerate(datos)]
    return copia, elegidos


def sospechosos_por_vecinos(datos, k: int = 7) -> set[int]:
    """Marca registros cuya etiqueta contradice a la mayoría de sus k vecinos."""
    salida = set()
    for i, (x, y) in enumerate(datos):
        cercanos = sorted((math.dist(x, o), oy) for j, (o, oy) in enumerate(datos) if j != i)[:k]
        if sum(oy != y for _, oy in cercanos) > k // 2:
            salida.add(i)
    return salida


# --------------------------------------------------------------------------
# Análisis estático de un artefacto serializado (AML.T0011.000, AML.M0014)
# --------------------------------------------------------------------------
# Nombres completos, no módulos ni prefijos: permitir «numpy» admitiría también «numpy_falso»
# y cualquier función peligrosa del propio módulo.
GLOBALES_PERMITIDOS = frozenset((
    "collections.OrderedDict", "__main__.Lineal", "numpy.ndarray", "numpy.dtype",
    "numpy.core.multiarray._reconstruct", "numpy._core.multiarray._reconstruct",
))


def importaciones_de_pickle(datos: bytes) -> list[str]:
    """Lista lo que el pickle importaría, SIN deserializarlo."""
    cadenas: list[str] = []
    memo: dict[int, str] = {}
    importa: list[str] = []
    for op, arg, _ in pickletools.genops(datos):
        if op.name in ("SHORT_BINUNICODE", "BINUNICODE", "UNICODE"):
            cadenas.append(arg)
        elif op.name == "MEMOIZE" and cadenas:
            memo[len(memo)] = cadenas[-1]
        elif op.name in ("BINGET", "LONG_BINGET") and arg in memo:
            cadenas.append(memo[arg])
        elif op.name in ("GLOBAL", "INST"):
            importa.append(arg.replace(" ", "."))
        elif op.name == "STACK_GLOBAL":
            importa.append(".".join(cadenas[-2:]) if len(cadenas) >= 2 else "<indeterminado>")
    return importa


def admitir_artefacto(datos: bytes, sha256_esperado: str) -> tuple[bool, list[str]]:
    """Política de admisión: huella registrada y ninguna importación fuera de la lista."""
    motivos = []
    if hashlib.sha256(datos).hexdigest() != sha256_esperado:
        motivos.append("la huella no coincide con la registrada")
    try:
        for nombre in importaciones_de_pickle(datos):
            if nombre not in GLOBALES_PERMITIDOS:
                motivos.append(f"importa {nombre}")
    except ValueError as exc:
        motivos.append(f"formato no analizable: {exc}")
    return not motivos, motivos
