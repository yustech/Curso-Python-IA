"""Textos para mostrar por pantalla.

Las funciones de este módulo devuelven cadenas: no usan ``print``.
"""

from datetime import date

from .gestor import GestorIncidencias
from .modelos import ESTADOS, PRIORIDADES, Incidencia

ANCHO = 78


def linea(incidencia: Incidencia) -> str:
    """Devuelve una incidencia en una línea de columnas alineadas.

    Columnas: id a la derecha en 4; dos espacios; prioridad a la izquierda en
    10; estado en 10; asignada_a en 12, o un guion si está vacía; y el título
    al final sin relleno.

    >>> from datetime import date
    >>> linea(Incidencia(7, "No funciona el correo", "Ada", date(2026, 11, 2), "alta"))
    '   7  alta      abierta   -           No funciona el correo'
    """
    asignada = incidencia.asignada_a or "-"
    return (
        f"{incidencia.id:>4}  {incidencia.prioridad:<10}{incidencia.estado:<10}"
        f"{asignada:<12}{incidencia.titulo}"
    )


def listado(incidencias: list[Incidencia]) -> str:
    """Devuelve una tabla con cabecera, una línea de guiones y una línea por incidencia.

    La cabecera usa los mismos anchos que ``linea`` con los rótulos "ID",
    "PRIORIDAD", "ESTADO", "ASIGNADA A" y "TÍTULO". La línea de guiones mide
    ``ANCHO``. Si no hay incidencias devuelve "No hay incidencias.".
    """
    if not incidencias:
        return "No hay incidencias."
    cabecera = f"{'ID':>4}  {'PRIORIDAD':<10}{'ESTADO':<10}{'ASIGNADA A':<12}TÍTULO"
    return "\n".join([cabecera, "-" * ANCHO] + [linea(incidencia) for incidencia in incidencias])


def resumen(gestor: GestorIncidencias, hoy: date) -> str:
    """Devuelve el informe de situación con el formato del enunciado.

    La pendiente más antigua es la que más días lleva abierta a fecha de
    ``hoy``; a igualdad de días, la de menor identificador.
    """
    por_estado = gestor.contar_por("estado")
    pendientes = gestor.pendientes()
    por_prioridad = {}
    for incidencia in pendientes:
        por_prioridad[incidencia.prioridad] = por_prioridad.get(incidencia.prioridad, 0) + 1

    lineas = ["=" * ANCHO, f"{'INFORME DE INCIDENCIAS':^{ANCHO}}".rstrip(), "=" * ANCHO]
    lineas.append(f"Fecha del informe: {hoy.isoformat()}")
    lineas.append(f"Total de incidencias: {len(gestor)}")
    lineas.append("")
    lineas.append("Por estado")
    for estado in ESTADOS:
        lineas.append(f"  {estado:<12}{por_estado.get(estado, 0):>4}")
    lineas.append("")
    lineas.append("Pendientes por prioridad")
    for prioridad in reversed(PRIORIDADES):
        lineas.append(f"  {prioridad:<12}{por_prioridad.get(prioridad, 0):>4}")
    lineas.append("")
    if pendientes:
        antigua = max(pendientes, key=lambda i: (i.dias_abierta(hoy), -i.id))
        lineas.append(
            f"Pendiente más antigua: n.º {antigua.id}, {antigua.dias_abierta(hoy)} días"
        )
    else:
        lineas.append("Pendiente más antigua: ninguna")
    lineas.append("=" * ANCHO)
    return "\n".join(lineas)
