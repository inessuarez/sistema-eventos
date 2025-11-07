# main.py
from services.Evento_service import EventoService
from datetime import datetime

def input_no_vacio(texto: str) -> str:
    valor = input(texto).strip()
    while not valor:
        valor = input("No puede estar vacío. " + texto).strip()
    return valor

def mostrar_menu_principal():
    print("\n===== PLATAFORMA DE EVENTOS =====")
    print("1. Iniciar sesión (elegir usuario)")
    print("2. Registrar nuevo usuario")
    print("3. Listar eventos")
    print("4. Modo asistente: reservar entradas")
    print("5. Modo organizador: crear evento")
    print("6. Ver mis reservas")
    print("0. Salir")

def seleccionar_usuario(servicio: EventoService):
    usuarios = servicio.listar_usuarios()
    if not usuarios:
        print("No hay usuarios. Registra uno primero.")
        return None
    print("\n--- Usuarios disponibles ---")
    for idx, u in enumerate(usuarios, start=1):
        rol = "Organizador" if u.is_organizador() else "Asistente"
        print(f"{idx}. {u.nombre} ({u.email}) [{rol}]  id={u.id}")
    opt = input("Elige usuario (número): ").strip()
    if not opt.isdigit() or int(opt) < 1 or int(opt) > len(usuarios):
        print("Opción no válida.")
        return None
    user = usuarios[int(opt)-1]
    print(f"Has iniciado sesión como: {user.nombre}")
    return user.id

def registrar_usuario(servicio: EventoService):
    print("\n--- Registrar usuario ---")
    tipo = input("Tipo (asistente/organizador): ").strip().lower()
    nombre = input_no_vacio("Nombre: ")
    email = input_no_vacio("Email: ")
    try:
        user = servicio.registrar_usuario(tipo, nombre, email)
        print(f"Usuario creado con id: {user.id}")
        return user.id
    except ValueError as e:
        print("Error:", e)
        return None

def listar_eventos(servicio: EventoService):
    print("\n--- Lista de eventos ---")
    eventos = servicio.listar_eventos()
    if not eventos:
        print("No hay eventos.")
        return
    for ev in eventos:
        print(f"- {ev.id} | {ev.nombre} | {ev.fecha_hora} | {ev.localizacion}")
        for te in ev.tipos_entrada.values():
            print(f"    * {te.nombre}: {te.precio}€ (stock {te.stock})")

def crear_evento(servicio: EventoService, usuario_id: str):
    if not usuario_id:
        print("Primero inicia sesión como organizador.")
        return
    usuario = servicio.obtener_usuario(usuario_id)
    if not usuario.is_organizador():
        print("Este usuario no es organizador.")
        return

    print("\n--- Crear evento ---")
    nombre = input_no_vacio("Nombre del evento: ")
    descripcion = input_no_vacio("Descripción: ")
    fecha_txt = input_no_vacio("Fecha y hora (YYYY-MM-DD HH:MM): ")
    fecha_hora = datetime.strptime(fecha_txt, "%Y-%m-%d %H:%M")

    print("\n-- Localización --")
    pais = input_no_vacio("País: ")
    ciudad = input_no_vacio("Ciudad: ")
    direccion = input_no_vacio("Dirección: ")
    recinto = input("Recinto/sala (opcional): ")

    tipos_entrada = []
    while True:
        add = input("¿Añadir tipo de entrada? (s/n): ").strip().lower()
        if add != "s":
            break
        nombre_tipo = input_no_vacio("  Nombre del tipo: ")
        precio = float(input_no_vacio("  Precio: "))
        stock = int(input_no_vacio("  Stock: "))
        tipos_entrada.append((nombre_tipo, precio, stock))

    try:
        evento = servicio.crear_evento_desde_datos(
            organizador_id=usuario_id,
            nombre=nombre,
            descripcion=descripcion,
            fecha_hora=fecha_hora,
            pais=pais,
            ciudad=ciudad,
            direccion=direccion,
            recinto=recinto,
            tipos_entrada=tipos_entrada
        )
        print(f"Evento creado con id: {evento.id}")
    except ValueError as e:
        print("Error:", e)

def reservar(servicio: EventoService, usuario_id: str):
    if not usuario_id:
        print("Primero inicia sesión como asistente.")
        return
    usuario = servicio.obtener_usuario(usuario_id)
    if usuario.is_organizador():
        print("Este usuario es organizador. Usa un asistente para reservar.")
        return

    print("\n--- Reservar entradas ---")
    listar_eventos(servicio)
    evento_id = input_no_vacio("ID del evento al que quieres ir: ")

    lineas = []
    while True:
        tipo = input("Tipo de entrada (ENTER para terminar): ").strip()
        if not tipo:
            break
        cantidad = int(input_no_vacio("Cantidad: "))
        lineas.append((tipo, cantidad))

    if not lineas:
        print("No se especificaron entradas.")
        return

    ok, bruto, con_desc = servicio.previsualizar_reserva(evento_id, lineas)
    if not ok:
        print("No hay stock suficiente.")
        return

    print(f"Precio sin descuento: {bruto}€")
    if con_desc != bruto:
        print(f"Se aplica promoción. Precio final: {con_desc}€")
    else:
        print(f"Precio final: {con_desc}€")

    confirmar = input("¿Confirmar reserva? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Reserva cancelada.")
        return

    try:
        reserva = servicio.crear_reserva(usuario_id, evento_id, lineas)
        print("Reserva creada correctamente:")
        print(reserva)
    except ValueError as e:
        print("Error al crear la reserva:", e)

def ver_mis_reservas(servicio: EventoService, usuario_id: str):
    if not usuario_id:
        print("Inicia sesión primero.")
        return
    reservas = servicio.listar_reservas_usuario(usuario_id)
    if not reservas:
        print("No tienes reservas.")
        return
    print("\n--- Tus reservas ---")
    for r in reservas:
        print(r)
        print("-"*20)

def main():
    servicio = EventoService()
    usuario_actual_id = None

    while True:
        mostrar_menu_principal()
        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            usuario_actual_id = seleccionar_usuario(servicio)
        elif opcion == "2":
            usuario_actual_id = registrar_usuario(servicio)
        elif opcion == "3":
            listar_eventos(servicio)
        elif opcion == "4":
            reservar(servicio, usuario_actual_id)
        elif opcion == "5":
            crear_evento(servicio, usuario_actual_id)
        elif opcion == "6":
            ver_mis_reservas(servicio, usuario_actual_id)
        elif opcion == "0":
            print("Hasta luego.")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    main()
