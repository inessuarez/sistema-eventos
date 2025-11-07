class TipoEntrada:
    def __init__(self, nombre: str, precio: float, stock: int):
        if precio < 0:
            raise ValueError("El precio no puede ser negativo.")
        if stock < 0:
            raise ValueError("El stock no puede ser negativo.")
        self.nombre = nombre
        self.precio = float(precio)
        self.stock = int(stock)

    def hay_stock(self, cantidad: int) -> bool:
        return cantidad > 0 and self.stock >= cantidad

    def descontar(self, cantidad: int) -> None:
        nuevo = self.stock - cantidad
        if nuevo < 0:
            raise ValueError("Stock insuficiente para este tipo de entrada.")
        self.stock = nuevo

    def __str__(self) -> str:
        return f"TipoEntrada(nombre={self.nombre}, precio={self.precio:.2f}, stock={self.stock})"
