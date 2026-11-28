"""Análisis de las incidencias con pandas.

Esta capa mira el conjunto de incidencias como una tabla. No modifica las
incidencias ni el gestor: recibe datos y devuelve tablas y cifras.
"""

from datetime import date

import pandas as pd

from .modelos import CAMPOS, ESTADOS, PRIORIDADES

PENDIENTES = ("abierta", "en_curso")


def a_tabla(incidencias) -> pd.DataFrame:
    """Convierte un iterable de incidencias en un DataFrame.

    Una fila por incidencia y las columnas de ``CAMPOS``, en ese orden.
    ``id`` es entero y ``fecha_alta`` y ``fecha_cierre`` son fechas; el cierre
    de una incidencia sin cerrar es un valor ausente. Sin incidencias devuelve
    un DataFrame vacío con esas mismas columnas.

    Pista: cada incidencia sabe convertirse en una fila con ``a_fila()``.
    """
    tabla = pd.DataFrame([incidencia.a_fila() for incidencia in incidencias], columns=CAMPOS)
    tabla["id"] = tabla["id"].astype(int)
    tabla["fecha_alta"] = pd.to_datetime(tabla["fecha_alta"], format="%Y-%m-%d")
    tabla["fecha_cierre"] = pd.to_datetime(tabla["fecha_cierre"], format="%Y-%m-%d", errors="coerce")
    return tabla


def dias_de_resolucion(tabla: pd.DataFrame) -> pd.Series:
    """Devuelve los días que tardó en cerrarse cada incidencia cerrada.

    El índice es el ``id`` de la incidencia y el valor un entero: los días
    entre el alta y el cierre. Solo aparecen las que tienen fecha de cierre.
    """
    cerradas = tabla.dropna(subset=["fecha_cierre"]).set_index("id")
    return (cerradas["fecha_cierre"] - cerradas["fecha_alta"]).dt.days.rename("dias")


def tabla_estado_prioridad(tabla: pd.DataFrame) -> pd.DataFrame:
    """Devuelve cuántas incidencias hay de cada estado y prioridad.

    Filas: los cuatro estados, en el orden de ``ESTADOS``. Columnas: las cuatro
    prioridades, en el orden de ``PRIORIDADES``. Las combinaciones sin
    incidencias valen 0 y todos los valores son enteros.
    """
    conteo = pd.crosstab(tabla["estado"], tabla["prioridad"])
    return conteo.reindex(index=list(ESTADOS), columns=list(PRIORIDADES), fill_value=0)


def resumen_por_tecnico(tabla: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una fila por técnico con las columnas asignadas, pendientes y cerradas.

    - ``asignadas``: incidencias que tiene asignadas.
    - ``pendientes``: las que están abiertas o en curso.
    - ``cerradas``: las que están cerradas.

    Las incidencias sin técnico se agrupan bajo "Sin asignar". El índice es el
    técnico; las filas van de más a menos asignadas y, a igualdad, por orden
    alfabético.
    """
    datos = tabla.assign(
        tecnico=tabla["asignada_a"].replace("", "Sin asignar"),
        pendiente=tabla["estado"].isin(PENDIENTES),
        cerrada=tabla["estado"] == "cerrada",
    )
    resumen = datos.groupby("tecnico").agg(
        asignadas=("id", "count"),
        pendientes=("pendiente", "sum"),
        cerradas=("cerrada", "sum"),
    ).astype(int)
    return resumen.reset_index().sort_values(
        ["asignadas", "tecnico"], ascending=[False, True]).set_index("tecnico")


def indicadores(tabla: pd.DataFrame, hoy: date | None = None) -> dict:
    """Devuelve las cifras principales del servicio.

    Claves:

    - "total": número de incidencias (int).
    - "pendientes": abiertas o en curso (int).
    - "porcentaje_pendientes": float con un decimal; 0.0 si no hay incidencias.
    - "sin_asignar": pendientes que no tienen técnico (int).
    - "dias_medios_resolucion": media de ``dias_de_resolucion`` con un decimal,
      o ``None`` si no hay ninguna cerrada.
    - "antiguedad_maxima": días que lleva abierta la pendiente más antigua,
      contados hasta ``hoy``; 0 si no hay pendientes.

    ``hoy`` es por defecto la fecha actual.
    """
    hoy = hoy or date.today()
    pendientes = tabla[tabla["estado"].isin(PENDIENTES)]
    dias = dias_de_resolucion(tabla)
    antiguedad = 0
    if len(pendientes):
        antiguedad = int((pd.Timestamp(hoy) - pendientes["fecha_alta"].min()).days)
    return {
        "total": len(tabla),
        "pendientes": len(pendientes),
        "porcentaje_pendientes": round(len(pendientes) / len(tabla) * 100, 1) if len(tabla) else 0.0,
        "sin_asignar": int((pendientes["asignada_a"] == "").sum()),
        "dias_medios_resolucion": round(float(dias.mean()), 1) if len(dias) else None,
        "antiguedad_maxima": antiguedad,
    }
