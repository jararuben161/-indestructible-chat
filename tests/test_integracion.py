import socket
import threading
import time
import pytest
import server

# Un puerto distinto al de tu chat real, para no chocar con el
PUERTO_PRUEBA = 65200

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
    # esperamos un poquito a que el servidor termine de arrancar
    time.sleep(0.5)


# Despues de cada test, cierra todos los clientes que se abrieron
@pytest.fixture(autouse=True)
def cerrar_clientes():
    yield
    for cliente in clientes_abiertos:
        cliente.close()
    clientes_abiertos.clear()
    # damos tiempo al servidor para que los saque de su lista
    time.sleep(0.3)


# Conecta un cliente real al servidor y le envia su nombre
def conectar_cliente(nombre):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect(("127.0.0.1", PUERTO_PRUEBA))
    s.send(nombre.encode("utf-8"))
    # esperamos para que el nombre no se pegue con el primer mensaje
    time.sleep(0.2)
    clientes_abiertos.append(s)
    return s


# Envia un mensaje desde un cliente
def enviar_mensaje(s, texto):
    s.send(texto.encode("utf-8"))


# Lee TODO lo que le llego a un cliente hasta que pasa medio segundo en silencio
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


# CASO POSITIVO: un mensaje llega a TODOS los demas clientes
def test_mensaje_llega_a_todos_los_demas():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")
    carla = conectar_cliente("Carla")

    enviar_mensaje(ana, "hola a todos")

    assert recibir_todo(beto) == "Ana: hola a todos"
    assert recibir_todo(carla) == "Ana: hola a todos"
    # Ana no recibe su propio mensaje
    assert recibir_todo(ana) == ""


# CASO POSITIVO: los mensajes llegan en el orden correcto
def test_mensajes_llegan_en_orden():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")

    enviar_mensaje(ana, "uno")
    time.sleep(0.1)
    enviar_mensaje(ana, "dos")
    time.sleep(0.1)
    enviar_mensaje(ana, "tres")

    assert recibir_todo(beto) == "Ana: unoAna: dosAna: tres"


# CASO POSITIVO: un mensaje no se pierde ni se duplica
def test_mensaje_no_se_duplica():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")

    enviar_mensaje(ana, "hola")

    recibido = recibir_todo(beto)
    assert recibido.count("Ana: hola") == 1


# CASO POSITIVO: varios clientes envian al mismo tiempo
def test_varios_clientes_envian_a_la_vez():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")
    carla = conectar_cliente("Carla")

    # cada cliente envia su mensaje desde un hilo distinto
    envios = [
        (ana, "mensaje de Ana"),
        (beto, "mensaje de Beto"),
        (carla, "mensaje de Carla"),
    ]
    hilos = []
    for cliente, texto in envios:
        hilo = threading.Thread(target=enviar_mensaje, args=(cliente, texto))
        hilo.start()
        hilos.append(hilo)
    for hilo in hilos:
        hilo.join()

    recibido_ana = recibir_todo(ana)
    assert "Beto: mensaje de Beto" in recibido_ana
    assert "Carla: mensaje de Carla" in recibido_ana
    # Ana no recibe su propio mensaje
    assert "Ana:" not in recibido_ana


# CASO NEGATIVO: un mensaje vacio no se reenvia a nadie
def test_mensaje_vacio_no_se_reenvia():
    ana = conectar_cliente("Ana")
    beto = conectar_cliente("Beto")

    enviar_mensaje(ana, "     ")

    assert recibir_todo(beto) == ""