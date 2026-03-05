import socket
import threading
import json
import os
import psutil

NOMBRE_SUCURSAL = "Cine Norte"
PORT = 5000 
ARCHIVO_DATOS = "datos_norte.json"

USUARIOS = {"admin": "1234", "jesus": "4444", "sofia": "1111"}
REGISTRO_COMPRAS = {}

def cargar_datos():
    if not os.path.exists(ARCHIVO_DATOS):
        datos = {"peliculas": {"Avatar 3": 50, "Deadpool 3": 40}}
        with open(ARCHIVO_DATOS, "w") as f:
            json.dump(datos, f, indent=4)
    with open(ARCHIVO_DATOS, "r") as f:
        return json.load(f)

def guardar_datos(datos):
    with open(ARCHIVO_DATOS, "w") as f:
        json.dump(datos, f, indent=4)

def manejar_cliente(conn, addr):
    try:
        data = conn.recv(1024).decode()
        if not data:
            return
        
        partes = data.split("|")
        comando_info = partes[0].split()
        comando = comando_info[0].upper()
        rol_cliente = partes[1].lower() if len(partes) > 1 else "invitado"
        user_cliente = partes[2] if len(partes) > 2 else "Invitado"
        
        respuesta = ""

        if comando == "LOGIN":
            u, p = comando_info[1], comando_info[2]
            if u in USUARIOS and USUARIOS[u] == p:
                rol = "admin" if u == "admin" else "cliente"
                respuesta = f"OK|{rol}|Usted ha ingresado al sistema exitosamente."
            else:
                respuesta = "ERROR|Las credenciales que usted proporcionó son incorrectas."

        elif comando == "LISTAR_PROC" and rol_cliente == "admin":
            procesos = []
            for proc in psutil.process_iter(['pid', 'name']):
                procesos.append(f"PID: {proc.info['pid']} - Nombre: {proc.info['name']}")
                if len(procesos) >= 10: break
            respuesta = "LISTA DE PROCESOS:\n" + "\n".join(procesos)

        elif comando == "KILL_PROC" and rol_cliente == "admin":
            try:
                pid = int(comando_info[1])
                p = psutil.Process(pid)
                p.terminate()
                respuesta = f"ÉXITO|Usted ha finalizado el proceso con PID {pid}."
            except Exception as e:
                respuesta = f"ERROR|No se pudo finalizar el proceso: {str(e)}"

        elif comando == "LISTAR":
            datos = cargar_datos()
            respuesta = f"Cartelera de {NOMBRE_SUCURSAL}: {json.dumps(datos['peliculas'])}"

        elif comando == "COMPRAR":
            if rol_cliente == "invitado":
                respuesta = "ERROR|Usted debe iniciar sesión para realizar una compra."
            elif rol_cliente == "admin":
                respuesta = "ERROR|Usted tiene un rol de administrador y no puede realizar compras."
            else:
                pelicula = " ".join(comando_info[1:])
                datos = cargar_datos()
                if pelicula in datos["peliculas"] and datos["peliculas"][pelicula] > 0:
                    datos["peliculas"][pelicula] -= 1
                    guardar_datos(datos)
                    respuesta = f"ÉXITO|Su boleto para '{pelicula}' ha sido adquirido en {NOMBRE_SUCURSAL}."
                else:
                    respuesta = "ERROR|La película no existe o se han agotado los boletos."

        elif comando == "MONITOREO" and rol_cliente == "admin":
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            respuesta = f"ESTADO DEL SERVIDOR ({NOMBRE_SUCURSAL}):\nUso de CPU: {cpu}%\nUso de RAM: {ram}%"

        else:
            respuesta = "ERROR|El comando es inválido o usted no tiene permisos suficientes."

        conn.send(respuesta.encode())
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

def iniciar_servidor():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('0.0.0.0', PORT))
    s.listen(5)
    print(f"--- SERVIDOR {NOMBRE_SUCURSAL} ACTIVO (PUERTO {PORT}) ---")

    while True:
        c, a = s.accept()
        threading.Thread(target=manejar_cliente, args=(c, a)).start()

if __name__ == "__main__":
    iniciar_servidor()