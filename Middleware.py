import socket
import random

SERVIDORES = [("172.25.250.10", 5000), ("172.25.250.11", 5001)]

def iniciar_middleware():
    m = socket.socket()
    m.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    m.bind(('0.0.0.0', 6000))
    m.listen(10)
    print(">>> Middleware Balanceador iniciado en puerto 6000")

    while True:
        cli_conn, _ = m.accept()
        peticion = cli_conn.recv(1024).decode()
        if not peticion:
            cli_conn.close()
            continue
            
        intentos = SERVIDORES.copy()
        random.shuffle(intentos)
        
        exito = False
        for addr in intentos:
            try:
                s_real = socket.socket()
                s_real.settimeout(1)
                s_real.connect(addr)
                s_real.send(peticion.encode())
                res = s_real.recv(4096)
                cli_conn.send(res)
                s_real.close()
                exito = True
                break
            except:
                continue
        
        if not exito:
            cli_conn.send("ERROR|Los servidores no se encuentran disponibles en este momento.".encode())
        
        cli_conn.close()

if __name__ == "__main__":
    iniciar_middleware()