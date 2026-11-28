"""Módulo 8 - Proyecto final: gestor de incidencias. SOLUCIÓN DE REFERENCIA.

Paquete con la lógica de la aplicación:

    excepciones.py   errores propios
    modelos.py       la clase Incidencia y sus reglas
    gestor.py        GestorIncidencias: las operaciones sobre el conjunto
    almacen.py       guardar y cargar en CSV
    informes.py      textos para mostrar por pantalla
    analisis.py      análisis del conjunto con pandas
"""


from .excepciones import (
    DatosNoValidos,
    ErrorDeAlmacen,
    ErrorDeIncidencias,
    IncidenciaNoEncontrada,
    TransicionNoValida,
)
from .gestor import GestorIncidencias
from .modelos import ESTADOS, PRIORIDADES, Incidencia

__all__ = [
    "ESTADOS",
    "PRIORIDADES",
    "DatosNoValidos",
    "ErrorDeAlmacen",
    "ErrorDeIncidencias",
    "GestorIncidencias",
    "Incidencia",
    "IncidenciaNoEncontrada",
    "TransicionNoValida",
]
