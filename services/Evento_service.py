from datetime import datetime, timedelta
from typing import Dict, List, Tuple

from models.Usuario import Usuario, Asistente, Organizador
from models.Evento import Evento
from models.Localizacion import Localizacion
from models.TipoEntrada import TipoEntrada
from models.Reserva import Reserva, LineaReserva


class EventoService:
    def __init__(self):
        self.usuarios: Dict[str, Usuario] = {}
        self.eventos: Dict[str, Evento] = {}
        self.reservas: List[Reserva] = []
        self._seed_datos_demo()

    # ---------------- SEED ----------------
    def _seed_datos_demo(self):
        # crear un organizador y un asistente por defecto
        org = Organizador("Organizador Demo", "organizador@demo.com")
        asist = Asistente("Asistente Demo", "asistente@demo.com")
        self.usuarios[org.id] = org
        self.usuarios[asist.id] = asist

        # crear 5 eventos de ejemplo
        hoy = datetime.now()
        eventos_demo = [
            {
                "nombre": "Feria Tecnológica",
                "descripcion": "Exposición de startups y charlas.",
                "fecha": hoy + timedelta(days=5),
                "loc": ("España", "A Coruña", "Av. Marina 12", "Palexco"),
                "entradas": [("General", 15.0, 100), ("VIP", 40.0, 20)]
            },
            {
                "nombre": "Concierto de Otoño",
                "descripcion": "Música en directo.",
                "fecha": hoy + timedelta(days=10),
                "loc": ("España", "Santiago", "Praza do Obradoiro", "Auditorio"),
                "entradas": [("Pista", 25.0, 150), ("Grada", 18.0, 80)]
            },
            {
                "nombre": "Jornada de Aviación",
                "descripcion": "Charlas y exhibiciones.",
                "fecha": hoy + timedelta(days=15),
                "loc": ("España", "A Coruña", "Base Alvedro", "Hangar 2"),
                "entradas": [("General", 20.0, 120), ("VIP", 55.0, 15)]
            },
            {
                "nombre": "Seminario de Defensa",
                "descripcion": "Mesa redonda y networking.",
                "fecha": hoy + timedelta(days=20),
                "loc": ("España", "Madrid", "Pº Castellana 100", "Sala 3"),
                "entradas": [("Asistente", 30.0, 60)]
            },
            {
                "nombre": "Expo Universitaria",
                "descripcion": "Orientación académica.",
                "fecha": hoy + timedelta(days=25),
                "loc": ("España", "Vigo", "Rúa do Porto 5", "IFEVIGO"),
                "entradas": [("General", 10.0, 200)]
            },
        ]

        for evd in eventos_demo:
            loc = Localizacion(*evd["loc"])
            ev = Evento(
                nombre=evd["nombre"],
                descripcion=evd["descripcion"],
                fecha_hora=evd["fecha"],
                organizador_id=org.id,
                localizacion=loc,
            )
            for nombre_tipo, precio, stock in evd["entradas"]:
                ev.agregar_tipo_entrada(TipoEntrada(nombre_tipo, precio, stock))
            self.eventos[ev.id] = ev
            org.eventos_creados.append(ev.id)

    # ---------------- USUARIOS ----------------
    def registrar_usuario(self, tipo: str, nombre: str, email: str) -> Usuario:
        tipo = tipo.lower()
        if tipo == "asistente":
            user = Asistente(nombre, email)
        elif tipo == "organizador":
            user = Organizador(nombre, email)
        else:
            raise ValueError("Tipo de usuario no válido (use 'asistente' u 'organizador').")
        self.usuarios[user.id] = user
        return user

    def listar_usuarios(self) -> List[Usuario]:
        return list(self.usuarios.values())

    def obtener_usuario(self, usuario_id: str) -> Usuario:
        user = self.usuarios.get(usuario_id)
        if not user:
            raise ValueError("Usuario no encontrado.")
        return user

    # ---------------- EVENTOS ----------------
    def crear_evento_desde_datos(
        self,
        organizador_id: str,
        nombre: str,
        descripcion: str,
        fecha_hora: datetime,
        pais: str,
        ciudad: str,
        direccion: str,
        recinto: str,
        tipos_entrada: List[Tuple[str, float, int]],
    ) -> Evento:
        org = self.usuarios.get(organizador_id)
        if not org or not org.is_organizador():
            raise ValueError("Solo un organizador puede crear eventos.")

        loc = Localizacion(pais, ciudad, direccion, recinto)
        evento = Evento(nombre, descripcion, fecha_hora, organizador_id, loc)

        for nombre_tipo, precio, stock in tipos_entrada:
            evento.agregar_tipo_entrada(TipoEntrada(nombre_tipo, precio, stock))

        self.eventos[evento.id] = evento
        if isinstance(org, Organizador):
            org.eventos_creados.append(evento.id)
        return evento

    def listar_eventos(self) -> List[Evento]:
        return list(self.eventos.values())

    def obtener_evento(self, evento_id: str) -> Evento:
        ev = self.eventos.get(evento_id)
        if not ev:
            raise ValueError("Evento no encontrado.")
        return ev

    # ---------------- RESERVAS ----------------
    def previsualizar_reserva(self, evento_id: str, lineas_solicitadas: List[Tuple[str, int]]):
        evento = self.obtener_evento(evento_id)
        lineas_dict = {n: c for n, c in lineas_solicitadas}
        if not evento.validar_stock(lineas_dict):
            return False, 0.0, 0.0

        bruto = 0.0
        total_entradas = 0
        for nombre_tipo, cantidad in lineas_solicitadas:
            te = evento.tipos_entrada[nombre_tipo]
            bruto += te.precio * cantidad
            total_entradas += cantidad

        total_con_desc = bruto
        if total_entradas >= 5:
            total_con_desc = round(bruto * 0.9, 2)

        return True, round(bruto, 2), total_con_desc

    def crear_reserva(self, asistente_id: str, evento_id: str, lineas_solicitadas: List[Tuple[str, int]]) -> Reserva:
        user = self.usuarios.get(asistente_id)
        if not user or user.is_organizador():
            raise ValueError("Solo un asistente puede hacer reservas.")

        evento = self.obtener_evento(evento_id)
        lineas_dict = {n: c for n, c in lineas_solicitadas}
        if not evento.validar_stock(lineas_dict):
            raise ValueError("No hay stock suficiente para alguna de las entradas.")

        lineas_reserva: List[LineaReserva] = []
        for nombre_tipo, cantidad in lineas_solicitadas:
            te = evento.tipos_entrada[nombre_tipo]
            lineas_reserva.append(LineaReserva(nombre_tipo, cantidad, te.precio))

        reserva = Reserva(user.id, evento.id, lineas_reserva)
        self.aplicar_promociones(reserva)
        evento.descontar_stock(lineas_dict)
        self.reservas.append(reserva)

        if hasattr(user, "historial"):
            user.historial.append(reserva)

        return reserva

    def aplicar_promociones(self, reserva: Reserva) -> None:
        total_entradas = sum(l.cantidad for l in reserva.lineas)
        if total_entradas >= 5:
            reserva.aplicar_descuento(0.10)

    def listar_reservas_usuario(self, usuario_id: str) -> List[Reserva]:
        return [r for r in self.reservas if r.usuario_id == usuario_id]
