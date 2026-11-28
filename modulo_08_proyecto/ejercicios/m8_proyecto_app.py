"""Módulo 8 - Proyecto final: aplicación de consola del gestor de incidencias. SOLUCIÓN DE REFERENCIA.

Este fichero es la única parte del proyecto que habla con el usuario: usa
``input`` y ``print``, captura los errores de la aplicación y decide cuándo
se guarda. Toda la lógica está en el paquete ``incidencias``.

Uso: python m8_proyecto_app.py [fichero.csv]
"""

import logging
import sys
from datetime import date
from pathlib import Path


from incidencias import almacen, informes
from incidencias.excepciones import ErrorDeAlmacen, ErrorDeIncidencias
from incidencias.gestor import GestorIncidencias


logger = logging.getLogger(__name__)

RUTA_POR_DEFECTO = Path("incidencias.csv")

MENU = """
GESTOR DE INCIDENCIAS
1. Alta de incidencia
2. Listar todas
3. Listar pendientes
4. Buscar por texto
5. Cambiar estado
6. Asignar a un técnico
7. Informe
0. Guardar y salir
"""


def _pedir_id() -> int:
    texto = input("Número de incidencia: ").strip()
    try:
        return int(texto)
    except ValueError as error:
        raise ErrorDeIncidencias(f"Número no válido: {texto}") from error

def _alta(gestor: GestorIncidencias) -> None:
    titulo = input("Título: ")
    solicitante = input("Solicitante: ")
    prioridad = input("Prioridad (baja, media, alta, critica) [media]: ").strip().lower()
    incidencia = gestor.crear(titulo, solicitante, prioridad or "media")
    print(f"Creada la incidencia {incidencia.id}.")

def _listar_todas(gestor: GestorIncidencias) -> None:
    print(informes.listado(list(gestor)))

def _listar_pendientes(gestor: GestorIncidencias) -> None:
    print(informes.listado(gestor.pendientes()))

def _buscar(gestor: GestorIncidencias) -> None:
    texto = input("Texto que buscar en el título: ")
    print(informes.listado(gestor.filtrar(texto=texto)))


def _cambiar_estado(gestor: GestorIncidencias) -> None:
    identificador = _pedir_id()
    nuevo = input("Nuevo estado (abierta, en_curso, resuelta, cerrada): ").strip().lower()
    incidencia = gestor.cambiar_estado(identificador, nuevo)
    print(f"La incidencia {incidencia.id} pasa a {incidencia.estado}.")


def _asignar(gestor: GestorIncidencias) -> None:
    identificador = _pedir_id()
    tecnico = input("Técnico: ")
    incidencia = gestor.asignar(identificador, tecnico)
    print(f"La incidencia {incidencia.id} queda asignada a {incidencia.asignada_a}.")


def _informe(gestor: GestorIncidencias) -> None:
    print(informes.resumen(gestor, date.today()))


# Un diccionario de funciones en lugar de una cadena de if/elif
OPCIONES = {
    "1": _alta,
    "2": _listar_todas,
    "3": _listar_pendientes,
    "4": _buscar,
    "5": _cambiar_estado,
    "6": _asignar,
    "7": _informe,
}

def main(ruta=RUTA_POR_DEFECTO) -> int:
    """Ejecuta la aplicación. Devuelve 0 si termina bien y 1 si no puede arrancar.

    Contrato que comprueban los tests:

    1. Carga las incidencias de ``ruta``. Si lanza ``ErrorDeAlmacen``,
       imprime un mensaje que empieza por "Error:" y devuelve 1 sin pedir nada.
    2. Repite: imprime ``MENU`` y pide una opción con ``input``.
    3. Una opción que no existe imprime "Opción no válida." y vuelve al menú.
    4. Si una operación lanza ``ErrorDeIncidencias``, imprime "Error: " y el
       mensaje de la excepción, y vuelve al menú. El programa no termina.
    5. La opción 0 guarda las incidencias en ``ruta`` y devuelve 0.

    Datos que pide cada opción, en este orden y con un ``input`` por dato:

    - 1: título, solicitante y prioridad. Una prioridad vacía es "media".
         Imprime "Creada la incidencia N."
    - 4: el texto que buscar.
    - 5: el número de incidencia y el nuevo estado.
    - 6: el número de incidencia y el nombre del técnico.
    - 2, 3 y 7 no piden nada.

    Un número de incidencia que no es un entero se trata como un error de la
    aplicación: mensaje "Error: ..." y vuelta al menú, sin pedir el dato
    siguiente.
    """
    try:
        gestor = GestorIncidencias(almacen.cargar(ruta))
    except ErrorDeAlmacen as error:
        print(f"Error: no se pueden cargar los datos. {error}")
        return 1

    while True:
        print(MENU)
        opcion = input("Opción: ").strip()
        if opcion == "0":
            almacen.guardar(ruta, gestor)
            print("Datos guardados. Hasta luego.")
            return 0
        accion = OPCIONES.get(opcion)
        if accion is None:
            print("Opción no válida.")
            continue
        try:
            accion(gestor)
        except ErrorDeIncidencias as error:
            logger.warning("Operación rechazada: %s", error)
            print(f"Error: {error}")


if __name__ == "__main__":
    logging.basicConfig(filename="incidencias.log", encoding="utf-8", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    raise SystemExit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA_POR_DEFECTO))