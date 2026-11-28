"""
Genera `requirements.txt` con hashes SHA-256 (modo "hash-checking" de pip).

Por qué: el Dockerfile instala con `pip install --require-hashes`, de modo que
cada paquete queda bloqueado no solo a su versión (`==`) sino al archivo exacto
publicado en PyPI. Si alguien reemplaza un paquete en el índice, la instalación
falla en lugar de instalar código distinto. Lo exige la regla de SonarCloud
"Using dependencies without locking resolved versions is security-sensitive".

Uso (desde la raíz del backend):
    python scripts/generar_hashes_requirements.py

Al agregar o actualizar una dependencia:
    1. Cambia o agrega la línea `paquete==versión` en requirements.txt
       (se aceptan líneas con o sin hashes; los hashes viejos se descartan).
    2. Ejecuta este script: vuelve a escribir requirements.txt con los hashes
       de TODOS los archivos de esa versión en PyPI (wheels de cada sistema y
       el código fuente), así sirve igual en Docker (Linux) que en Windows/Mac.

Requisitos: solo la biblioteca estándar de Python y acceso a https://pypi.org.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

REQUIREMENTS = Path(__file__).resolve().parent.parent / "requirements.txt"
PYPI_JSON = "https://pypi.org/pypi/{name}/{version}/json"
LINEA_PAQUETE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)==([^\s;\\]+)")


def leer_paquetes(texto: str) -> list[tuple[str, str]]:
    """Devuelve [(nombre, versión)] en el orden del archivo, ignorando hashes y comentarios."""
    paquetes = []
    for linea in texto.splitlines():
        coincidencia = LINEA_PAQUETE.match(linea)
        if coincidencia:
            paquetes.append((coincidencia.group(1), coincidencia.group(2)))
    return paquetes


def hashes_de_pypi(nombre: str, version: str) -> list[str]:
    """SHA-256 de todos los archivos publicados en PyPI para esa versión exacta."""
    url = PYPI_JSON.format(name=nombre, version=version)
    with urllib.request.urlopen(url, timeout=30) as respuesta:
        datos = json.load(respuesta)
    hashes = sorted({archivo["digests"]["sha256"] for archivo in datos["urls"]})
    if not hashes:
        raise RuntimeError(f"PyPI no tiene archivos para {nombre}=={version}")
    return hashes


def main() -> int:
    paquetes = leer_paquetes(REQUIREMENTS.read_text(encoding="utf-8"))
    if not paquetes:
        print("No se encontraron líneas 'paquete==versión' en requirements.txt")
        return 1

    bloques = [
        "# Generado por scripts/generar_hashes_requirements.py — no editar los hashes a mano.",
        "# Para cambiar una versión: edita 'paquete==versión' y vuelve a ejecutar el script.",
    ]
    for nombre, version in paquetes:
        hashes = hashes_de_pypi(nombre, version)
        lineas = [f"{nombre}=={version} \\"]
        lineas += [f"    --hash=sha256:{h} \\" for h in hashes[:-1]]
        lineas.append(f"    --hash=sha256:{hashes[-1]}")
        bloques.append("\n".join(lineas))
        print(f"{nombre}=={version}: {len(hashes)} hashes")

    REQUIREMENTS.write_text("\n".join(bloques) + "\n", encoding="utf-8", newline="\n")
    print(f"\nrequirements.txt actualizado ({len(paquetes)} paquetes).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
