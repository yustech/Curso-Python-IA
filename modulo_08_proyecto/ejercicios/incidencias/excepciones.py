"""Excepciones del gestor de incidencias.

Jerarquía que hay que definir:

    ErrorDeIncidencias (Exception)      base de todos los errores de la aplicación
    ├── DatosNoValidos                  un dato de una incidencia no vale
    ├── IncidenciaNoEncontrada          no existe una incidencia con ese identificador
    ├── TransicionNoValida              el cambio de estado no está permitido
    └── ErrorDeAlmacen                  el fichero de datos no se puede leer

``IncidenciaNoEncontrada(identificador)`` guarda el identificador en el
atributo ``identificador`` y su mensaje es "No existe la incidencia 7".

``TransicionNoValida(actual, nuevo)`` guarda los dos estados en los atributos
``actual`` y ``nuevo`` y su mensaje es "No se puede pasar de cerrada a abierta".
"""

class ErrorDeIncidencias(Exception):
    """Base de todos los errores de la aplicación."""

class DatosNoValidos(ErrorDeIncidencias):
    """Un dato de una incidencia no es válido."""

class IncidenciaNoEncontrada(ErrorDeIncidencias):
    """No existe una incidencia con ese identificador."""

    def __init__(self, identificador):  
        self.identificador = identificador
        super().__init__(f"No existe la incidencia {identificador}")

class TransicionNoValida(ErrorDeIncidencias):
    """El cambio de estado no está permitido."""

    def __init__(self, actual, nuevo):
        self.actual = actual
        self.nuevo = nuevo
        super().__init__(f"No se puede pasar de {actual} a {nuevo}")

class ErrorDeAlmacen(ErrorDeIncidencias):
    """El fichero de datos no se puede leer."""
