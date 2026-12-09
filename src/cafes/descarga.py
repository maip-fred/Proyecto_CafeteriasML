"""Descarga de las fuentes a `data/raw/` y registro en `data/manifest.csv` (PLAN.md §6.3).

Uso:

    just datos                      # baja lo que falte hasta el nivel CAFES_NIVEL
    just datos --solo denue_2020_11 # solo esa fuente
    just verificar                  # revisa los SHA-256 contra el manifest

Si un archivo ya existe y su SHA-256 coincide con el manifest, no se vuelve a bajar. Si existe
pero no está en el manifest (por ejemplo, porque se bajó a mano), se registra con la fecha de
modificación del archivo.

Trampa del INEGI: una URL que no existe responde 200 con una página HTML. Por eso cada descarga
se valida como zip antes de aceptarla.
"""

import argparse
import csv
import hashlib
import re
import sys
import urllib.request
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from cafes import config

COLUMNAS_MANIFEST = [
    "fuente",
    "edicion",
    "url",
    "archivo",
    "fecha_descarga",
    "bytes",
    "sha256",
    "licencia",
    "cita",
]

_AGENTE = "Mozilla/5.0 (X11; Linux x86_64)"  # genérico: no se manda ningún dato del equipo
_BLOQUE = 1 << 20


def sha256(ruta: Path) -> str:
    """Devuelve el SHA-256 de un archivo, leyéndolo por bloques."""
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        while bloque := f.read(_BLOQUE):
            h.update(bloque)
    return h.hexdigest()


def es_zip(ruta: Path) -> bool:
    """Indica si el archivo es un zip legible (y no, por ejemplo, la página HTML de error)."""
    if not zipfile.is_zipfile(ruta):
        return False
    try:
        with zipfile.ZipFile(ruta) as zf:
            return len(zf.namelist()) > 0
    except zipfile.BadZipFile:
        return False


def fecha_diccionario_denue(ruta: Path) -> str | None:
    """Lee la fecha del diccionario de datos de un zip del DENUE y la devuelve como 'mm/aaaa'.

    El diccionario empieza con una línea como "DICCIONARIO DE DATOS DENUE (25/11/2026)". Las
    ediciones 2010 y 2015 no traen diccionario, y entonces devuelve None.
    """
    with zipfile.ZipFile(ruta) as zf:
        nombres = [
            n for n in zf.namelist() if "diccionario" in n.lower() and n.lower().endswith(".csv")
        ]
        if not nombres:
            return None
        with zf.open(nombres[0]) as f:
            primera = f.readline().decode("latin-1")
    m = re.search(r"\((\d{2})/(\d{2})/(\d{4})\)", primera)
    return f"{m.group(2)}/{m.group(3)}" if m else None


def leer_manifest(ruta: Path = config.MANIFEST) -> dict[str, dict[str, str]]:
    """Lee el manifest como un diccionario indexado por la clave de la fuente."""
    if not ruta.exists():
        return {}
    with open(ruta, newline="", encoding="utf-8") as f:
        return {fila["fuente"]: fila for fila in csv.DictReader(f)}


def escribir_manifest(filas: dict[str, dict[str, str]], ruta: Path = config.MANIFEST) -> None:
    """Escribe el manifest ordenado por clave de fuente."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS_MANIFEST)
        w.writeheader()
        for clave in sorted(filas):
            w.writerow({c: filas[clave].get(c, "") for c in COLUMNAS_MANIFEST})


def _relativa(ruta: Path) -> str:
    """Ruta relativa a la raíz del proyecto, con `/`, para que el manifest sea igual en cualquier sistema."""
    try:
        return ruta.resolve().relative_to(config.RAIZ).as_posix()
    except ValueError:
        return ruta.as_posix()


def _fila(fuente: config.Fuente, url: str, ruta: Path, fecha: str) -> dict[str, str]:
    """Fila de `manifest.csv` para un archivo descargado: origen, tamaño, SHA-256, licencia y cita."""
    return {
        "fuente": fuente.clave,
        "edicion": fuente.edicion,
        "url": url,
        "archivo": _relativa(ruta),
        "fecha_descarga": fecha,
        "bytes": str(ruta.stat().st_size),
        "sha256": sha256(ruta),
        "licencia": fuente.licencia,
        "cita": fuente.cita,
    }


def _bajar(url: str, destino: Path) -> Path:
    """Baja una URL a un archivo temporal junto al destino y devuelve su ruta."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_name(destino.name + ".parcial")
    peticion = urllib.request.Request(url, headers={"User-Agent": _AGENTE})
    with urllib.request.urlopen(peticion, timeout=120) as r, open(tmp, "wb") as f:
        while bloque := r.read(_BLOQUE):
            f.write(bloque)
    return tmp


def descargar(
    fuente: config.Fuente, manifest: dict[str, dict[str, str]], forzar: bool = False
) -> dict[str, str]:
    """Asegura que la fuente esté en `data/raw/` y devuelve su fila del manifest.

    Args:
        fuente: la fuente a descargar (ver `config.FUENTES`).
        manifest: el manifest actual, indexado por clave de fuente.
        forzar: si es True, vuelve a bajar aunque el archivo ya exista.

    Returns:
        La fila del manifest para esa fuente.

    Raises:
        RuntimeError: si ninguna URL entrega un zip válido, si la edición vigente ya no es la
            esperada, o si el archivo local ya no coincide con su SHA-256 del manifest.
    """
    destino = fuente.destino
    previa = manifest.get(fuente.clave)
    if destino.exists() and not forzar:
        h = sha256(destino)
        if previa and previa["sha256"] == h:
            return previa
        if previa:
            raise RuntimeError(
                f"{fuente.clave}: {destino} no coincide con el SHA-256 del manifest. "
                "Si el cambio es intencional, vuelve a bajarla con --forzar."
            )
        url = next((u for u in fuente.urls if Path(u).name == destino.name), fuente.urls[0])
        fecha = datetime.fromtimestamp(destino.stat().st_mtime, UTC).date().isoformat()
        print(f"  {fuente.clave}: ya estaba en data/raw; se registra en el manifest")
        return _fila(fuente, url, destino, fecha)

    for url in fuente.urls:
        print(f"  {fuente.clave}: bajando {url}")
        try:
            tmp = _bajar(url, destino)
        except OSError as e:
            print(f"    falló ({e}); se intenta la siguiente URL")
            continue
        if not es_zip(tmp):
            tmp.unlink()
            print("    no es un zip (probablemente la página HTML de 'no existe'); siguiente URL")
            continue
        if fuente.edicion_esperada:
            fecha_dic = fecha_diccionario_denue(tmp)
            if fecha_dic != fuente.edicion_esperada:
                tmp.unlink()
                raise RuntimeError(
                    f"{fuente.clave}: la URL entregó la edición {fecha_dic}, no la "
                    f"{fuente.edicion_esperada}. Actualiza las ediciones en config.py."
                )
        tmp.replace(destino)
        return _fila(fuente, url, destino, datetime.now(UTC).date().isoformat())
    raise RuntimeError(f"{fuente.clave}: ninguna URL entregó un zip válido")


def descargar_todo(
    nivel: int = config.CAFES_NIVEL, solo: list[str] | None = None, forzar: bool = False
) -> int:
    """Descarga todas las fuentes hasta `nivel` (o solo las indicadas) y actualiza el manifest.

    Returns:
        El número de fuentes que fallaron.
    """
    manifest = leer_manifest()
    fuentes = [f for f in config.FUENTES if (f.clave in solo if solo else f.nivel <= nivel)]
    if solo:
        desconocidas = set(solo) - {f.clave for f in config.FUENTES}
        if desconocidas:
            raise SystemExit(f"Fuentes desconocidas: {sorted(desconocidas)}")
    errores = 0
    for fuente in fuentes:
        try:
            manifest[fuente.clave] = descargar(fuente, manifest, forzar=forzar)
        except RuntimeError as e:
            errores += 1
            print(f"  ERROR {e}")
        escribir_manifest(manifest)  # se guarda tras cada fuente, para no perder avance
    print(
        f"Listo: {len(fuentes) - errores} de {len(fuentes)} fuentes en data/raw ({config.MANIFEST.name})."
    )
    return errores


def verificar_manifest() -> list[str]:
    """Revisa que cada archivo del manifest exista y conserve su SHA-256.

    Returns:
        La lista de problemas encontrados; vacía si todo está bien.
    """
    problemas = []
    for clave, fila in leer_manifest().items():
        ruta = config.RAIZ / fila["archivo"]
        if not ruta.exists():
            problemas.append(f"{clave}: falta {fila['archivo']}")
        elif sha256(ruta) != fila["sha256"]:
            problemas.append(f"{clave}: el SHA-256 de {fila['archivo']} no coincide")
    return problemas


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de `python -m cafes.descarga` (receta `just datos`)."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--verificar", action="store_true", help="solo revisa los SHA-256")
    p.add_argument("--solo", nargs="+", metavar="CLAVE", help="claves de config.FUENTES")
    p.add_argument("--forzar", action="store_true", help="vuelve a bajar aunque ya exista")
    p.add_argument("--nivel", type=int, default=config.CAFES_NIVEL, help="nivel máximo (1 a 3)")
    a = p.parse_args(argv)
    if a.verificar:
        problemas = verificar_manifest()
        print("\n".join(problemas) if problemas else "Manifest verificado: todo coincide.")
        return 1 if problemas else 0
    return 1 if descargar_todo(a.nivel, a.solo, a.forzar) else 0


if __name__ == "__main__":
    sys.exit(main())
