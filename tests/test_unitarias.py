import server


# Un socket de mentira: guarda lo que "recibe" y lo que "envia"
class SocketFalso:
    def __init__(self, datos_a_recibir):
        self.datos = list(datos_a_recibir)
        self.enviados = []
        self.cerrado = False

    def recv(self, tamano):
        if len(self.datos) == 0:
            return b""
        dato = self.datos.pop(0)
        if isinstance(dato, Exception):
            raise dato
        return dato

    def send(self, mensaje):
        self.enviados.append(mensaje)

    def close(self):
        self.cerrado = True


# Un socket de mentira que siempre falla al enviar
class SocketRoto(SocketFalso):
    def send(self, mensaje):
        raise ConnectionResetError("conexion rota")


# Antes de cada test, se vacia la lista de clientes
import pytest

@pytest.fixture(autouse=True)
def limpiar_lista():
    server.clientlist.clear()


# CASO POSITIVO: el cliente se registra y se elimina al desconectarse
def test_cliente_se_elimina_al_desconectarse():
    cliente = SocketFalso([b"Ana"])
    server.new_client(cliente, ("127.0.0.1", 1111))
    assert cliente not in server.clientlist
    assert cliente.cerrado is True


# CASO POSITIVO: el mensaje llega a los demas con el nombre delante
def test_mensaje_llega_a_otros_con_nombre():
    otro = SocketFalso([])
    server.clientlist.append(otro)
    emisor = SocketFalso([b"Ana", b"hola"])
    server.new_client(emisor, ("127.0.0.1", 1111))
    assert otro.enviados == [b"Ana: hola"]


# CASO POSITIVO: el emisor NO recibe su propio mensaje
def test_emisor_no_recibe_su_propio_mensaje():
    emisor = SocketFalso([b"Ana", b"hola"])
    server.new_client(emisor, ("127.0.0.1", 1111))
    assert emisor.enviados == []


# CASO NEGATIVO: la conexion se cae en medio de la charla
def test_conexion_caida_no_rompe_el_servidor():
    cliente = SocketFalso([b"Ana", ConnectionResetError("se cayo")])
    server.new_client(cliente, ("127.0.0.1", 1111))
    assert cliente not in server.clientlist
    assert cliente.cerrado is True


# CASO NEGATIVO: enviar a un cliente roto no tumba al servidor
def test_envio_fallido_no_lanza_error():
    roto = SocketRoto([])
    server.clientlist.append(roto)
    emisor = SocketFalso([b"Ana", b"hola"])
    server.new_client(emisor, ("127.0.0.1", 1111))
    assert emisor not in server.clientlist