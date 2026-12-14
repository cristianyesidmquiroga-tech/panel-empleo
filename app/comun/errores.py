class NoExiste(Exception):
    pass


class DatoInvalido(Exception):
    pass


class Duplicada(Exception):
    def __init__(self, mensaje, coincidencias):
        super().__init__(mensaje)
        self.coincidencias = coincidencias
