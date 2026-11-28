"""Modelo de dominio: la incidencia y sus reglas."""

from dataclasses import dataclass
from datetime import date

from .excepciones import DatosNoValidos, TransicionNoValida

ESTADOS = ("abierta", "en_curso", "resuelta", "cerrada")
PRIORIDADES = ("baja", "media", "alta", "critica")

# Desde cada estado, a cuáles se puede pasar
TRANSICIONES = {
    "abierta": ("en_curso", "cerrada"),
    "en_curso": ("abierta", "resuelta"),
    "resuelta": ("en_curso", "cerrada"),
    "cerrada": (),
}

CAMPOS = ["id", "titulo", "solicitante", "prioridad", "estado", "asignada_a",
          "fecha_alta", "fecha_cierre"]


@dataclass
class Incidencia:
    """Una incidencia del equipo de soporte.

    Campos, en este orden:

    - ``id`` (int)
    - ``titulo`` (str)
    - ``solicitante`` (str)
    - ``fecha_alta`` (date)
    - ``prioridad`` (str), por defecto "media"
    - ``estado`` (str), por defecto "abierta"
    - ``asignada_a`` (str), por defecto la cadena vacía
    - ``fecha_cierre`` (date o None), por defecto None
    """


    id: int
    titulo: str
    solicitante: str
    fecha_alta: date
    prioridad: str = "media"
    estado: str = "abierta"
    asignada_a: str = ""
    fecha_cierre: date | None = None


    def __post_init__(self):
        """Limpia y valida los datos.

        Quita los espacios de alrededor de ``titulo``, ``solicitante`` y
        ``asignada_a``. Lanza ``DatosNoValidos`` con uno de estos mensajes:

        - "El título es obligatorio"
        - "El solicitante es obligatorio"
        - "Prioridad no válida: <valor>"
        - "Estado no válido: <valor>"
        """
        self.titulo = self.titulo.strip()
        self.solicitante = self.solicitante.strip()
        self.asignada_a = self.asignada_a.strip()
        if not self.titulo:
            raise DatosNoValidos("El título es obligatorio")
        if not self.solicitante:
            raise DatosNoValidos("El solicitante es obligatorio")
        if self.prioridad not in PRIORIDADES:
            raise DatosNoValidos(f"Prioridad no válida: {self.prioridad}")
        if self.estado not in ESTADOS:
            raise DatosNoValidos(f"Estado no válido: {self.estado}")

    @property
    def pendiente(self) -> bool:
        """Indica si la incidencia está abierta o en curso."""
        return self.estado in ("abierta", "en_curso")

    def cambiar_estado(self, nuevo: str, hoy: date) -> None:
        """Pasa la incidencia al estado ``nuevo``.

        Lanza ``DatosNoValidos`` ("Estado no válido: <valor>") si el estado no
        existe y ``TransicionNoValida`` si ``TRANSICIONES`` no permite el
        cambio desde el estado actual.

        Al pasar a "cerrada" se guarda ``hoy`` en ``fecha_cierre``.
        """
        if nuevo not in ESTADOS:
            raise DatosNoValidos(f"Estado no válido: {nuevo}")
        if nuevo not in TRANSICIONES[self.estado]:
            raise TransicionNoValida(self.estado, nuevo)
        self.estado = nuevo
        if nuevo == "cerrada":
            self.fecha_cierre = hoy

    def dias_abierta(self, hoy: date) -> int:
        """Días transcurridos desde el alta hasta el cierre o, si no está cerrada, hasta ``hoy``."""
        return ((self.fecha_cierre or hoy) - self.fecha_alta).days

    def a_fila(self) -> dict[str, str]:
        """Devuelve la incidencia como diccionario de cadenas, con las claves de ``CAMPOS``.

        Las fechas van en formato ISO y una fecha de cierre ausente es la
        cadena vacía. Es lo que se escribe en el CSV.
        """
        return {
            "id": str(self.id),
            "titulo": self.titulo,
            "solicitante": self.solicitante,
            "prioridad": self.prioridad,
            "estado": self.estado,
            "asignada_a": self.asignada_a,
            "fecha_alta": self.fecha_alta.isoformat(),
            "fecha_cierre": self.fecha_cierre.isoformat() if self.fecha_cierre else "",
        }

    @classmethod
    def desde_fila(cls, fila: dict[str, str]) -> "Incidencia":
        """Crea una incidencia a partir de un diccionario de cadenas como el de ``a_fila``.

        Es lo que se lee del CSV. Lanza ``DatosNoValidos`` si falta alguna
        clave, si el identificador no es un entero o si alguna fecha no es
        una fecha ISO, encadenando la excepción original. La validación de
        ``__post_init__`` se aplica igualmente.
        """
        try:
            return cls(
                id=int(fila["id"]),
                titulo=fila["titulo"],
                solicitante=fila["solicitante"],
                fecha_alta=date.fromisoformat(fila["fecha_alta"]),
                prioridad=fila["prioridad"],
                estado=fila["estado"],
                asignada_a=fila["asignada_a"],
                fecha_cierre=(
                    date.fromisoformat(fila["fecha_cierre"]) if fila["fecha_cierre"] else None
                ),
            )
        except (KeyError, ValueError, TypeError) as error:
            raise DatosNoValidos(f"Fila no válida: {error}") from error
