class Localizacion:
    def __init__(self, pais: str, ciudad: str, direccion: str, recinto: str = ""):
        if not pais or not ciudad or not direccion:
            raise ValueError("La localización debe tener al menos país, ciudad y dirección.")
        self.pais = pais
        self.ciudad = ciudad
        self.direccion = direccion
        self.recinto = recinto

    def __str__(self) -> str:
        extra = f", recinto={self.recinto}" if self.recinto else ""
        return f"{self.direccion}, {self.ciudad}, {self.pais}{extra}"
