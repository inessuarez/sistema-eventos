import uuid
from datetime import datetime
from typing import List


class LineaReserva:
    def __init__(self, tipo_entrada: str, cantidad: int, precio_unitario: float):
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser positiva.")
        self.tipo_entrada = tipo_entrada
        self.cantidad = cantidad
        self.precio_unitario = float(precio_unitario)

    def subtotal(self) -> float:
        return round(self.cantidad * self.precio_unitario, 2)


class Reserva:
    def __init__(self, usuario_id: str, evento_id: str, lineas: List[LineaReserva]):
        if not lineas:
            raise ValueError("La reserva debe tener al menos una línea.")
        self.id: str = str(uuid.uuid4())
        self.usuario_id: str = usuario_id
        self.evento_id: str = evento_id
        self.lineas: List[LineaReserva] = lineas
        self.fecha_reserva: datetime = datetime.now()
        self.descuento_aplicado: float = 0.0
        self.total: float = self.calcular_total()

    def calcular_total(self) -> float:
        return round(sum(l.subtotal() for l in self.lineas), 2)

    def aplicar_descuento(self, porcentaje: float) -> None:
        bruto = self.calcular_total()
        self.descuento_aplicado = porcentaje
        self.total = round(bruto * (1 - porcentaje), 2)

    def __str__(self) -> str:
        lineas_str = "\n".join(
            f"  - {l.tipo_entrada} x{l.cantidad} @ {l.precio_unitario:.2f}€ = {l.subtotal():.2f}€"
            for l in self.lineas
        )
        desc = f"{self.descuento_aplicado*100:.0f}%" if self.descuento_aplicado else "0%"
        return (
            f"Reserva(id={self.id}, usuario={self.usuario_id}, evento={self.evento_id}, fecha={self.fecha_reserva:%Y-%m-%d %H:%M})\n"
            f"{lineas_str}\n"
            f"Descuento: {desc}\n"
            f"Total: {self.total:.2f}€"
        )
