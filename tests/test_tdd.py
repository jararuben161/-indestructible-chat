import server


# Un mensaje normal es valido
def test_mensaje_normal_es_valido():
    assert server.validar_mensaje("hola") is True


# Un mensaje vacio NO es valido
def test_mensaje_vacio_no_es_valido():
    assert server.validar_mensaje("") is False


# Un mensaje de solo espacios NO es valido
def test_mensaje_con_solo_espacios_no_es_valido():
    assert server.validar_mensaje("     ") is False