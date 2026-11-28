"""Módulo 7 - Ejercicio 4: agrupar, agregar y combinar.

Todas las funciones reciben un DataFrame de ventas limpio que ya tiene la
columna ``importe``.
"""

import pandas as pd


def importe_por(df: pd.DataFrame, columna: str) -> pd.Series:
    """Devuelve el importe total por cada valor de ``columna``, de mayor a menor."""
    return df.groupby(columna)["importe"].sum().sort_values(ascending=False)


def cuota(df: pd.DataFrame, columna: str) -> pd.Series:
    """Devuelve el porcentaje del importe total que supone cada valor de ``columna``.

    De mayor a menor y redondeado a un decimal. La suma es 100, salvo redondeo.
    """
    totales = importe_por(df, columna)
    return (totales / totales.sum() * 100).round(1)


def resumen_por_vendedor(df: pd.DataFrame) -> pd.DataFrame:
cuota()
resumen_por_vendedor()
importe_mensual()
tabla_region_categoria()
producto_estrella()
con_objetivos()
python
Copiar
def resumen_por_vendedor(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una fila por vendedor con las columnas ventas, unidades, importe y ticket_medio.

    - ``ventas``: número de ventas.
    - ``unidades``: unidades vendidas.
    - ``importe``: importe total.
    - ``ticket_medio``: importe medio por venta, redondeado a dos decimales.

    El índice es el vendedor y las filas van de mayor a menor importe.
    """
    resumen = df.groupby("vendedor").agg(
        ventas=("importe", "count"),
        unidades=("unidades", "sum"),
        importe=("importe", "sum"),
        ticket_medio=("importe", "mean"),
    )
    resumen["ticket_medio"] = resumen["ticket_medio"].round(2)
    return resumen.sort_values("importe", ascending=False)


def importe_mensual(df: pd.DataFrame) -> pd.Series:
    """Devuelve el importe total de cada mes. El índice es el mes como texto "AAAA-MM", en orden."""
    meses = df["fecha"].dt.strftime("%Y-%m").rename("mes")
    return df.groupby(meses)["importe"].sum()


def tabla_region_categoria(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una tabla con las regiones en filas, las categorías en columnas y el importe total.

    Las combinaciones sin ventas valen 0.
    """
    return df.pivot_table(index="region", columns="categoria", values="importe", aggfunc="sum", fill_value=0)


def producto_estrella(df: pd.DataFrame) -> pd.Series:
    """Devuelve, para cada categoría, el producto con más unidades vendidas.

    El índice es la categoría y el valor el nombre del producto.
    """
    unidades = df.groupby(["categoria", "producto"])["unidades"].sum()
    return unidades.groupby("categoria").idxmax().map(lambda clave: clave[1]).rename("producto")


def con_objetivos(resumen: pd.DataFrame, objetivos: pd.DataFrame) -> pd.DataFrame:
    """Añade a un resumen por vendedor su objetivo y si lo ha cumplido.

    ``resumen`` es el resultado de ``resumen_por_vendedor``. ``objetivos`` tiene
    las columnas vendedor y objetivo. El resultado conserva el orden y el índice
    de ``resumen`` y añade las columnas:

    - ``objetivo``: el objetivo del vendedor. Ausente si no tiene.
    - ``cumplimiento``: importe entre objetivo, en porcentaje con un decimal.
    - ``cumplido``: ``True`` si el importe alcanza el objetivo.
    """
    combinado = resumen.merge(objetivos.set_index("vendedor"), how="left", left_index=True, right_index=True)
    combinado["cumplimiento"] = (combinado["importe"] / combinado["objetivo"] * 100).round(1)
    combinado["cumplido"] = combinado["importe"] >= combinado["objetivo"]
    return combinado
