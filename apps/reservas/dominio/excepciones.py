
from django.core.exceptions import ValidationError


class HorarioOcupado(ValidationError):
    """La franja pedida choca con otra reserva del mismo ítem.
    """

    def __init__(self, mensaje, ocupada=None, horarios_libres=(), alternativos=()):
        super().__init__(mensaje)
        self.ocupada = ocupada
        self.horarios_libres = list(horarios_libres)
        