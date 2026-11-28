"""Módulo 7 - Práctica 7: análisis de las ventas del año.

Un pequeño proceso de análisis completo: cargar, limpiar, calcular indicadores,
generar gráficos y exportar los resultados.

Uso:

    python m7_practica_analisis.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DATOS = Path(__file__).resolve().parent.parent / "datos"
SALIDA = Path(__file__).resolve().parent / "salida_practica_7"
COLUMNAS_TEXTO = ["vendedor", "region", "producto", "categoria"]


def cargar(ruta: str | Path) -> pd.DataFrame:
    """Lee el CSV de ventas con todas las columnas como texto."""
    return pd.read_csv(ruta, encoding="utf-8", dtype=str)


def preparar(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve las ventas limpias y con las columnas calculadas.

    1. Texto sin espacios sobrantes y con la inicial en mayúscula.
    2. Sin filas duplicadas.
    3. ``fecha`` como fecha (formato "AAAA-MM-DD"), ``unidades`` y ``precio``
       como números. ``precio`` admite coma decimal.
    4. Las regiones ausentes pasan a ser "Sin región".
    5. Se descartan las filas sin fecha, vendedor, unidades o precio válidos, y
       las que tienen unidades o precio menores o iguales que cero.
    6. ``unidades`` queda como entero.
    7. Columnas nuevas: ``importe`` (unidades por precio) y ``mes`` ("AAAA-MM").
    8. Filas ordenadas por fecha, con el índice renumerado desde 0. A igual
       fecha se conserva el orden original.

    No modifica el DataFrame recibido.
    """
    limpio = df.copy()
    for columna in COLUMNAS_TEXTO:
        limpio[columna] = limpio[columna].str.strip().str.capitalize()
    limpio = limpio.drop_duplicates()
    limpio["fecha"] = pd.to_datetime(limpio["fecha"], format="%Y-%m-%d", errors="coerce")
    limpio["unidades"] = pd.to_numeric(limpio["unidades"], errors="coerce")
    limpio["precio"] = pd.to_numeric(limpio["precio"].str.replace(",", "."), errors="coerce")
    limpio["region"] = limpio["region"].fillna("Sin región")
    limpio = limpio.dropna(subset=["fecha", "vendedor", "unidades", "precio"])
    limpio = limpio[(limpio["unidades"] > 0) & (limpio["precio"] > 0)]
    limpio = limpio.astype({"unidades": int})
    limpio["importe"] = limpio["unidades"] * limpio["precio"]
    limpio["mes"] = limpio["fecha"].dt.strftime("%Y-%m")
    return limpio.sort_values("fecha", kind="stable").reset_index(drop=True)


def indicadores(df: pd.DataFrame) -> dict:
    """Devuelve los indicadores principales de unas ventas preparadas.

    Claves:

    - "ventas": número de ventas (int).
    - "importe_total": float con dos decimales.
    - "ticket_medio": importe medio por venta, float con dos decimales.
    - "mejor_vendedor": el de mayor importe total.
    - "mejor_mes": el mes "AAAA-MM" de mayor importe total.
    - "producto_mas_vendido": el de más unidades.
    """
    return {
        "ventas": len(df),
        "importe_total": round(float(df["importe"].sum()), 2),
        "ticket_medio": round(float(df["importe"].mean()), 2),
        "mejor_vendedor": df.groupby("vendedor")["importe"].sum().idxmax(),
        "mejor_mes": df.groupby("mes")["importe"].sum().idxmax(),
        "producto_mas_vendido": df.groupby("producto")["unidades"].sum().idxmax(),
    }


def ranking_vendedores(df: pd.DataFrame, objetivos: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una fila por vendedor, de mayor a menor importe.

    Columnas, en este orden: vendedor, ventas, importe, objetivo, cumplimiento
    y cumplido. ``importe`` va redondeado a dos decimales, ``cumplimiento`` es
    el porcentaje del objetivo alcanzado con un decimal y ``cumplido`` indica
    si el importe llega al objetivo. El índice va de 0 en adelante.

    ``objetivos`` tiene las columnas vendedor y objetivo.
    """
    ranking = (
        df.groupby("vendedor")
        .agg(ventas=("importe", "count"), importe=("importe", "sum"))
        .reset_index()
        .merge(objetivos, on="vendedor", how="left")
        .sort_values("importe", ascending=False)
        .reset_index(drop=True)
    )
    ranking["importe"] = ranking["importe"].round(2)
    ranking["cumplimiento"] = (ranking["importe"] / ranking["objetivo"] * 100).round(1)
    ranking["cumplido"] = ranking["importe"] >= ranking["objetivo"]
    return ranking


def evolucion_mensual(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una fila por mes, en orden, con las columnas mes, importe y variacion.

    ``importe`` va redondeado a dos decimales. ``variacion`` es el cambio en
    porcentaje respecto al mes anterior, con un decimal; en el primer mes es
    un valor ausente. El índice va de 0 en adelante.
    """
    mensual = df.groupby("mes")["importe"].sum().round(2).reset_index()
    mensual["variacion"] = (mensual["importe"].pct_change() * 100).round(1)
    return mensual


def generar_graficos(df: pd.DataFrame, carpeta: str | Path) -> list[Path]:
    """Guarda dos gráficos en ``carpeta`` y devuelve sus rutas, en este orden.

    1. ``importe_por_vendedor.png``: barras, de mayor a menor importe.
    2. ``evolucion_mensual.png``: líneas con el importe de cada mes.

    Crea la carpeta si no existe. Cada gráfico lleva título y etiqueta en el
    eje Y. Las figuras se cierran después de guardarlas.
    """
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []

    por_vendedor = df.groupby("vendedor")["importe"].sum().sort_values(ascending=False)
    figura, ejes = plt.subplots(figsize=(8, 4.5))
    ejes.bar(por_vendedor.index, por_vendedor.values, color="#2b6cb0")
    ejes.set_title("Importe por vendedor")
    ejes.set_ylabel("Importe (€)")
    figura.tight_layout()
    rutas.append(carpeta / "importe_por_vendedor.png")
    figura.savefig(rutas[-1], dpi=150)
    plt.close(figura)

    mensual = df.groupby("mes")["importe"].sum()
    figura, ejes = plt.subplots(figsize=(8, 4.5))
    ejes.plot(mensual.index, mensual.values, marker="o", color="#2b6cb0")
    ejes.set_title("Evolución mensual")
    ejes.set_ylabel("Importe (€)")
    ejes.grid(True, alpha=0.3)
    ejes.tick_params(axis="x", rotation=45)
    figura.tight_layout()
    rutas.append(carpeta / "evolucion_mensual.png")
    figura.savefig(rutas[-1], dpi=150)
    plt.close(figura)

    return rutas


def exportar(tabla: pd.DataFrame, ruta: str | Path) -> None:
    """Escribe la tabla en un CSV en UTF-8, sin la columna del índice.

    Crea la carpeta de destino si no existe.
    """
    raise NotImplementedError


def main() -> None:
    """Ejecuta el análisis completo con los datos del módulo."""
    ventas = preparar(cargar(DATOS / "ventas_2026.csv"))
    objetivos = pd.read_csv(DATOS / "objetivos.csv")

    print("INDICADORES")
    for nombre, valor in indicadores(ventas).items():
        print(f"  {nombre:<22}{valor}")
    print()
    print("RANKING DE VENDEDORES")
    ranking = ranking_vendedores(ventas, objetivos)
    print(ranking.to_string(index=False))
    print()
    print("EVOLUCIÓN MENSUAL")
    print(evolucion_mensual(ventas).to_string(index=False))

    exportar(ranking, SALIDA / "ranking_vendedores.csv")
    exportar(evolucion_mensual(ventas), SALIDA / "evolucion_mensual.csv")
    for ruta in generar_graficos(ventas, SALIDA):
        print(f"Gráfico guardado en {ruta}")


if __name__ == "__main__":
    main()
