# chat-indestructible

Chat multiusuario en Python con sockets, reforzado con pruebas automáticas para comprobar que no se rompe ante desconexiones ni mensajes inválidos.

## Introducción

Un chat que funciona cuando todo sale bien es fácil de hacer. Lo difícil es que siga funcionando cuando algo falla: un cliente que se va de golpe, mensajes vacíos o varias personas escribiendo al mismo tiempo.

Este proyecto parte de un chat con sockets y lo vuelve confiable. Primero se escribieron pruebas que intentan romperlo, y después se mejoró el servidor hasta que las pasó todas.

## Desarrollo

### Herramientas

| Herramienta | Para qué se usó |
|---|---|
| Python (`socket`, `threading`) | Chat cliente-servidor con varios usuarios a la vez |
| Pytest | Escribir y ejecutar las pruebas |
| Coverage | Medir qué parte del servidor revisan las pruebas |

### Mejoras al servidor

- **Validación de mensajes.** Los mensajes vacíos o con solo espacios se ignoran y no se reenvían.
- **Envío seguro.** Si falla el envío a un cliente, el servidor lo avisa y sigue con los demás, en vez de cortar a todos.
- **Arranque como función.** `iniciar_servidor()` permite encender el servidor desde las pruebas, en otro puerto, sin interferir con el chat real.

### Pruebas

| Tipo | Qué comprueba |
|---|---|
| Unitarias | Funciones sueltas, como la validación de mensajes |
| Integración | Clientes reales conectados: el mensaje llega a todos los demás, en orden, sin duplicarse, aunque varios escriban a la vez, y los vacíos no se reenvían |
| TDD | Pruebas escritas antes de la mejora que las hace pasar |
| Desconexiones | El servidor actualiza su lista de clientes y los demás siguen chateando tras una salida normal, una abrupta y varias de golpe, y acepta clientes nuevos después |

Las desconexiones abruptas se simulan cerrando el socket sin avisar, como pasaría si se cae la red o se cierra la ventana.

**Cobertura:** cerca del 98 % del servidor (44 de 45 líneas ejecutadas por las pruebas).

### Estructura

```
server.py              Servidor del chat
client.py              Cliente del chat
tests/                 Pruebas con pytest
correr_pruebas.bat     Ejecuta las pruebas en Windows
```

## Conclusión

El proyecto muestra que las pruebas no son un trámite: **Pytest** convierte cada posible falla en una situación que se puede repetir, **Coverage** muestra qué falta revisar, y los **sockets con hilos** hacen posible atender a varias personas sin que una afecte a las otras.

