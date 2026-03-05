import socket

def enviar(comando_puro):
    try:
        c = socket.socket()
        c.connect(("127.0.0.1", 6000))
        mensaje = f"{comando_puro}|{rol_actual}|{usuario_actual}"
        c.send(mensaje.encode())
        res = c.recv(4096).decode()
        c.close()
        return res
    except:
        return "Error de conexión: El sistema de enlace no está disponible."

usuario_actual = "Invitado"
rol_actual = "invitado"

while True:
    print(f"\n--- SISTEMA DE GESTIÓN ({usuario_actual.upper()}) ---")
    print("1. Iniciar sesión")
    print("2. Consultar cartelera")
    print("3. Realizar compra de boleto")
    print("4. Monitoreo de recursos (Admin)")
    print("5. Listar procesos del sistema (Admin)")
    print("6. Finalizar un proceso específico (Admin)")
    print("7. Cerrar su sesión")
    print("8. Salir del sistema")
    
    op = input("Por favor, seleccione su opción: ")

    if op == "1":
        u = input("Nombre de usuario: ")
        p = input("Contraseña: ")
        res = enviar(f"LOGIN {u} {p}")
        if "OK" in res:
            partes = res.split("|")
            rol_actual = partes[1]
            usuario_actual = u
            print(f">> {partes[2]}")
        else:
            print(f">> {res}")

    elif op == "2":
        print(f">> {enviar('LISTAR')}")

    elif op == "3":
        p = input("Ingrese el nombre de la película que usted desea: ")
        print(f">> {enviar(f'COMPRAR {p}')}")

    elif op == "4":
        print(f">> {enviar('MONITOREO')}")

    elif op == "5":
        print(f">> {enviar('LISTAR_PROC')}")

    elif op == "6":
        pid = input("Ingrese el PID del proceso que usted desea finalizar: ")
        print(f">> {enviar(f'KILL_PROC {pid}')}")

    elif op == "7":
        usuario_actual, rol_actual = "Invitado", "invitado"
        print(">> Usted ha finalizado su sesión correctamente.")

    elif op == "8":
        print(">> El sistema se cerrará. Que tenga usted un excelente día.")
        break