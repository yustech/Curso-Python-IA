"""Persistencia de las incidencias en un fichero CSV."""

import csv
import logging
from pathlib import Path

from .excepciones import DatosNoValidos, ErrorDeAlmacen
from .modelos import CAMPOS, Incidencia

logger = logging.getLogger(__name__)


def guardar(ruta, incidencias) -> None:
    """Escribe las incidencias en un CSV con la cabecera ``CAMPOS``.

    ``incidencias`` es cualquier iterable de incidencias: una lista o el
    propio gestor. Si la carpeta no existe, se crea. Registra con
    ``logger.info`` cuántas se han guardado.
    """
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    filas = [incidencia.a_fila() for incidencia in incidencias]
    with open(ruta, "w", encoding="utf-8", newline="") as fichero:
        escritor = csv.DictWriter(fichero, fieldnames=CAMPOS)
        escritor.writeheader()
        escritor.writerows(filas)
    logger.info("Guardadas %d incidencias en %s", len(filas), ruta)


def cargar(ruta) -> list[Incidencia]:
    """Lee las incidencias de un CSV y las devuelve en una lista.

    Si el fichero no existe devuelve una lista vacía: es la primera vez que
    se ejecuta la aplicación. Lanza ``ErrorDeAlmacen`` con el mensaje
    "Línea N: <motivo>" si alguna fila no es válida, encadenando el
    ``DatosNoValidos`` original. La cabecera es la línea 1.
    """
    incidencias = []
    try:
        with open(ruta, encoding="utf-8", newline="") as fichero:
            for numero, fila in enumerate(csv.DictReader(fichero), start=2):
                try:
                    incidencias.append(Incidencia.desde_fila(fila))
                except DatosNoValidos as error:
                    raise ErrorDeAlmacen(f"Línea {numero}: {error}") from error
    except FileNotFoundError:
        logger.info("No existe %s: se empieza sin incidencias", ruta)
        return []
    logger.info("Cargadas %d incidencias de %s", len(incidencias), ruta)
    return incidencias
