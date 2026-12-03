import server
import pytest


# Un socket de mentira: guarda lo que "recibe" y lo que "envia"
class SocketFalso:
    def __init__(self, datos_a_recibir):
        self.datos = list(datos_a_recibir)
        self.enviados = []
        self.cerrado = False

    def recv(self, tamano):
        if len(self.datos) == 0:
            return b""
        return self.datos.pop(0)

    def send(self, mensaje):
        self.enviados.append(mensaje)

    def close(self):
        self.cerrado = True


# Un socket de mentira que siempre falla al enviar
class SocketRoto(SocketFalso):
    def send(self, mensaje):
        raise ConnectionResetError("conexion rota")


# Antes de cada test, se vacia la lista de clientes
@pytest.fixture(autouse=True)
def limpiar_lista():
    server.clientlist.clear()


# Un cliente roto NO debe impedir que los demas reciban los mensajes
def test_cliente_roto_no_impide_que_otros_reciban():
    roto = SocketRoto([])
    bueno = SocketFalso([])
    server.clientlist.append(roto)
    server.clientlist.append(bueno)

    emisor = SocketFalso([b"Ana", b"hola", b"adios"])
    server.new_client(emisor, ("127.0.0.1", 1111))

    assert bueno.enviados == [b"Ana: hola", b"Ana: adios"]