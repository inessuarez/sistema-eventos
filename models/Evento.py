import uuid
from datetime import datetime
from typing import Dict
from models.Localizacion import Localizacion
from models.TipoEntrada import TipoEntrada


class Evento:
    def __init__(self, nombre: str, descripcion: str, fecha_hora: datetime, organizador_id: str, localizacion: Localizacion):
        self.id: str = str(uuid.uuid4())
        self.nombre: str = nombre
        self.descripcion: str = descripcion
        self.fecha_hora: datetime = fecha_hora
        self.organizador_id: str = organizador_id
        self.localizacion: Localizacion = localizacion
        self.tipos_entrada: Dict[str, TipoEntrada] = {}

    def agregar_tipo_entrada(self, tipo: TipoEntrada) -> None:
        self.tipos_entrada[tipo.nombre] = tipo

    def validar_stock(self, lineas: dict) -> bool:
        for nombre_tipo, cantidad in lineas.items():
            te = self.tipos_entrada.get(nombre_tipo)
            if not te or not te.hay_stock(cantidad):
                return False
        return True

    def descontar_stock(self, lineas: dict) -> None:
        for nombre_tipo, cantidad in lineas.items():
            self.tipos_entrada[nombre_tipo].descontar(cantidad)

    def __str__(self) -> str:
        tipos = ", ".join(str(t) for t in self.tipos_entrada.values())
        return (
            f"Evento(id={self.id}, nombre={self.nombre}, fecha={self.fecha_hora}, "
            f"organizador={self.organizador_id}, lugar={self.localizacion})\n"
            f"  Tipos: {tipos}"
        )
