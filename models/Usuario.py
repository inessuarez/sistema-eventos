import uuid
from typing import List


class Usuario:
    def __init__(self, nombre: str, email: str):
        if not nombre:
            raise ValueError("El nombre no puede estar vacío.")
        if "@" not in email:
            raise ValueError("El email no es válido.")
        self.id: str = str(uuid.uuid4())
        self.nombre: str = nombre
        self.email: str = email

    def is_organizador(self) -> bool:
        return False

    def __str__(self) -> str:
        return f"Usuario(id={self.id}, nombre={self.nombre}, email={self.email})"


class Asistente(Usuario):
    def __init__(self, nombre: str, email: str):
        super().__init__(nombre, email)
        self.historial: List["Reserva"] = []

    def __str__(self) -> str:
        return f"Asistente(id={self.id}, nombre={self.nombre}, email={self.email})"


class Organizador(Usuario):
    def __init__(self, nombre: str, email: str):
        super().__init__(nombre, email)
        self.eventos_creados: List[str] = []

    def is_organizador(self) -> bool:
        return True

    def __str__(self) -> str:
        return f"Organizador(id={self.id}, nombre={self.nombre}, email={self.email})"
