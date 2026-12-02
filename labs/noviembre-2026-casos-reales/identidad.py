"""Cuatro maneras de creer en algo que el cliente controla (casos de noviembre de 2026).

Cada par ``*_vulnerable`` / ``*_seguro`` modela la DECISIÓN, no el producto:

1. Identidad deducida del origen de red (familia de GPUStack, CVE-2026-102895).
2. Un token que no es una cadena (familia de Xen Orchestra, CVE-2026-133469).
3. Autorizar un nombre y ejecutar otro (familia de GeoServer, CVE-2026-129243).
4. Claves derivadas de un generador no criptográfico (familia de HFS, CVE-2026-61500).

Todo ocurre en memoria: sin red, sin servidores y con datos inventados.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import random
import secrets

LOOPBACK = frozenset({"127.0.0.1", "::1"})
TOKENS_API = {"tok-7f3a9c": "ana"}


# --------------------------------------------- 1. el origen de red no es identidad

def usuario_vulnerable(ip_par: str, cabeceras: dict[str, str], token: str | None) -> str | None:
    """Trata cualquier petición "desde loopback" como el administrador incorporado."""
    ip = cabeceras.get("x-real-ip", ip_par)  # el cliente puede escribir esta cabecera
    if ip in LOOPBACK:
        return "admin"
    return TOKENS_API.get(token or "")


def ip_del_cliente(ip_par: str, cabeceras: dict[str, str], proxies: frozenset[str]) -> str:
    """La cabecera reenviada solo vale si la conexión viene de un proxy declarado."""
    if ip_par in proxies and "x-real-ip" in cabeceras:
        return cabeceras["x-real-ip"]
    return ip_par


def usuario_seguro(ip_par: str, cabeceras: dict[str, str], token: str | None) -> str | None:
    """La identidad sale de una credencial; la red solo puede restringir, nunca conceder."""
    return TOKENS_API.get(token or "")


# ------------------------------------------------------ 2. confusión de tipo

SESIONES = {"9b1d-admin": "administrador", "44aa-visor": "visor"}


def leer_cookie(valor: str):
    """Convención habitual en algunos marcos: ``j:`` indica "esto es JSON"."""
    return json.loads(valor[2:]) if valor.startswith("j:") else valor


def autenticar_vulnerable(valor_cookie: str) -> str | None:
    """Convierte el token en un filtro; un objeto vacío no filtra nada."""
    token = leer_cookie(valor_cookie)
    filtro = token if isinstance(token, dict) else {"id": token}
    for identificador, dueno in SESIONES.items():
        registro = {"id": identificador}
        if all(registro.get(k) == v for k, v in filtro.items()):
            return dueno  # con filtro == {} devuelve la PRIMERA sesión
    return None


def autenticar_seguro(valor_cookie: str) -> str | None:
    """Exige el tipo antes de usar el dato y compara en tiempo constante."""
    try:
        token = leer_cookie(valor_cookie)
    except json.JSONDecodeError:
        return None
    if not isinstance(token, str) or not token:
        return None
    for identificador, dueno in SESIONES.items():
        if hmac.compare_digest(identificador.encode(), token.encode()):
            return dueno
    return None


# ------------------------------------------- 3. autorizar A y despachar B

REGLAS = {"WFS.CreateStoredQuery": "admin", "WFS.GetCapabilities": "anonimo"}


def resolver_servicio(nombre: str) -> str:
    """Lo que hace el despachador: se queda con lo que sigue a la última barra."""
    return nombre.rsplit("/", 1)[-1].upper()


def autorizar_vulnerable(servicio: str, operacion: str, rol: str) -> str | None:
    """Comprueba la regla con el nombre crudo y ejecuta el nombre resuelto."""
    exigido = REGLAS.get(f"{servicio.upper()}.{operacion}")
    if exigido == "admin" and rol != "admin":
        return None
    return f"{resolver_servicio(servicio)}.{operacion}"  # sin regla = permitido


def autorizar_seguro(servicio: str, operacion: str, rol: str) -> str | None:
    """Canonicaliza UNA vez, decide sobre el resultado y niega lo que no tiene regla."""
    destino = f"{resolver_servicio(servicio)}.{operacion}"
    exigido = REGLAS.get(destino)
    if exigido is None or (exigido == "admin" and rol != "admin"):
        return None
    return destino


# ------------------------------------- 4. aleatoriedad que se puede reconstruir

def _deshacer_templado(y: int) -> int:
    """Invierte la función de salida de MT19937 (el generador de ``random``)."""
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    x = y
    for _ in range(5):
        x = y ^ ((x << 7) & 0x9D2C5680)
    y = x
    x = y ^ (y >> 11)
    return y ^ (x >> 11)


def clonar_generador(salidas: list[int]) -> random.Random:
    """Con 624 salidas de 32 bits consecutivas se reconstruye todo el estado."""
    if len(salidas) != 624:
        raise ValueError("hacen falta exactamente 624 salidas consecutivas de 32 bits")
    estado = tuple(_deshacer_templado(s) for s in salidas) + (624,)
    clon = random.Random()  # nosec B311
    clon.setstate((3, estado, None))
    return clon


class ServidorConPrngDebil:
    """Publica identificadores del MISMO generador con el que firma las sesiones."""

    def __init__(self, semilla: int = 2026) -> None:
        self._rng = random.Random(semilla)  # nosec B311
        self.ids_publicos = [self._rng.getrandbits(32) for _ in range(624)]
        self._clave = self._rng.getrandbits(128).to_bytes(16, "big")

    def firmar(self, usuario: str) -> str:
        return hmac.new(self._clave, usuario.encode(), hashlib.sha256).hexdigest()

    def valida(self, usuario: str, firma: str) -> bool:
        return hmac.compare_digest(self.firmar(usuario), firma)


def falsificar_firma(ids_publicos: list[int], usuario: str) -> str:
    """Lo que hace quien observa las salidas: recalcular la clave y firmar."""
    clave = clonar_generador(ids_publicos).getrandbits(128).to_bytes(16, "big")
    return hmac.new(clave, usuario.encode(), hashlib.sha256).hexdigest()


class ServidorSeguro(ServidorConPrngDebil):
    """Clave del generador del sistema operativo: las salidas públicas no la revelan."""

    def __init__(self, semilla: int = 2026) -> None:
        super().__init__(semilla)
        self._clave = secrets.token_bytes(32)
