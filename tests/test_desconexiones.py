import socket
import struct
import threading
import time
import pytest
import server

# Otro puerto, distinto al del chat real y al de los tests de integracion
PUERTO_PRUEBA = 65300

# Aqui se anotan los clientes abiertos para cerrarlos al final de cada test
clientes_abiertos = []


# Enciende el servidor UNA vez para todos los tests de este archivo
@pytest.fixture(scope="module", autouse=True)
def servidor_de_prueba():
    hilo = threading.Thread(
        target=server.iniciar_servidor,
        args=("127.0.0.1", PUERTO_PRUEBA),
        daemon=True,
    )
    hilo.start()
    time.sleep(0.5)


# Despues de cada test, cierra los clientes que sigan abiertos
@pytest.fixture(autouse=True)
def cerrar_clientes():
    yield
    for cliente in clientes_abiertos:
        try:
            cliente.close()
        except OSError:
            pass
    clientes_abiertos.clear()
    time.sleep(0.3)


# Conecta un cliente real y le envia su nombre
def conectar_cliente(nombre):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect(("127.0.0.1", PUERTO_PRUEBA))
    s.send(nombre.encode("utf-8"))
    time.sleep(0.2)
    clientes_abiertos.append(s)
    return s


# Envia un mensaje desde un cliente
def enviar_mensaje(s, texto):
    s.send(texto.encode("utf-8"))


# Lee todo lo que le llego a un cliente hasta que hay medio segundo de silencio
def recibir_todo(s):
    s.settimeout(0.5)
    texto = ""
    while True:
        try:
            datos = s.recv(1024)
        except socket.timeout:
            break
        if not datos:
            break
        texto = texto + datos.decode("utf-8")
    return texto


# Desconexion NORMAL: el cliente cierra la puerta
def cortar_normal(s):
    s.close()
    time.sleep(0.3)


# Desconexion ABRUPTA: el cliente desaparece de golpe, sin despedirse
def cortar_de_golpe(s):
    # linger (1, 0) significa: al cerrar, corta la conexion sin avisar
    s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    s.close()
    time.sleep(0.3)


# El servidor se da cuenta de que un cliente se fue y actualiza su lista
def test_servidor_actualiza_la_lista_al_desconectarse():
    cantidad_inicial = len(server.clientlist)

    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")
    assert len(server.clientlist) == cantidad_inicial + 2

    cortar_normal(beto)
    assert len(server.clientlist) == cantidad_inicial + 1


# Los demas siguen chateando despues de una desconexion normal
def test_otros_siguen_chateando_tras_desconexion_normal():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")
    carla = conectar_cliente("Carla")

    cortar_normal(carla)

    enviar_mensaje(ana, "seguimos aqui")
    assert recibir_todo(beto) == "Ana: seguimos aqui"

    enviar_mensaje(beto, "yo tambien")
    assert recibir_todo(ana) == "Beto: yo tambien"


# Los demas siguen chateando despues de una desconexion ABRUPTA
def test_otros_siguen_chateando_tras_desconexion_abrupta():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")
    carla = conectar_cliente("Carla")

    cortar_de_golpe(carla)

    enviar_mensaje(ana, "seguimos aqui")
    assert recibir_todo(beto) == "Ana: seguimos aqui"

    enviar_mensaje(beto, "yo tambien")
    assert recibir_todo(ana) == "Beto: yo tambien"


# Varios clientes se van de golpe y los que quedan no se ven afectados
def test_varios_clientes_se_van_de_golpe():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")
    carla = conectar_cliente("Carla")
    diego = conectar_cliente("Diego")

    cortar_de_golpe(carla)
    cortar_de_golpe(diego)

    enviar_mensaje(ana, "quedamos dos")
    assert recibir_todo(beto) == "Ana: quedamos dos"


# El servidor sigue vivo: un cliente nuevo puede entrar despues de las caidas
def test_servidor_acepta_clientes_nuevos_tras_las_caidas():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")

    cortar_de_golpe(ana)
    cortar_de_golpe(beto)

    elena = conectar_cliente("Elena")
    federico = conectar_cliente("Federico")

    enviar_mensaje(elena, "hola, soy nueva")
    assert recibir_todo(federico) == "Elena: hola, soy nueva"