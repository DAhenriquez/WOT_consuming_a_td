# Laboratorio de Simulación: Web of Things (WoT) con Python

Este repositorio contiene un laboratorio práctico para comprender el estándar **Web of Things (WoT)** de la W3C. Su objetivo es demostrar cómo producir y consumir una *Thing Description* (TD) utilizando la librería `wotpy` en Python, aislando los componentes mediante Docker.

Es un entorno 100% simulado (no requiere hardware) diseñado para estudiar la interacción asíncrona entre nodos IoT.

## Arquitectura del Laboratorio

El laboratorio levanta dos contenedores que interactúan dentro de una red virtual interna:

1. **Servidor (`node`):** Actúa como un *Exposed Thing*. Genera lecturas de gas simuladas matemáticamente y expone sus capacidades mediante un servidor HTTP local.
2. **Cliente (`client`):** Actúa como un *Consumed Thing*. Un script temporal que descubre la TD del nodo, se conecta, ejecuta acciones y escucha eventos.

### Estructura del Proyecto
```text
WOT/
├── docker-compose.yml          # Orquesta la ejecución simultánea del lab
├── server/
│   ├── Dockerfile              
│   ├── requirements.txt
│   ├── sensor_core.py          # Simulador matemático (generador de datos ficticios)
│   └── exposed_thing.py        # Expone la Thing Description y maneja la API
└── client/
    ├── Dockerfile              
    ├── requirements.txt
    └── consumed_thing.py       # Consume la TD e interactúa con el servidor

```

## Conceptos WoT Implementados (Affordances)

El nodo simulado expone tres capacidades principales para interactuar:

* 📖 **Property (`gasLevel`):** Demuestra la lectura de variables. Retorna un nivel de gas simulado en ppm.
* ⚙️ **Action (`calibrate`):** Demuestra el envío de instrucciones (POST). Recibe un factor numérico que altera la matemática de la simulación.
* 🚨 **Event (`gasAlert`):** Demuestra el patrón de suscripción asíncrona. Notifica al cliente de forma automática si la simulación cruza el umbral de los 120 ppm.

## Requisitos

* [Docker](https://docs.docker.com/get-docker/) y [Docker Compose](https://docs.docker.com/compose/install/) instalados.

## Cómo ejecutar la simulación

Para levantar el entorno completo y observar cómo el cliente y el servidor conversan en tiempo real:

1. Abre una terminal en la raíz del proyecto (`WOT/`).
2. Ejecuta el siguiente comando para construir y lanzar ambos contenedores simultáneamente:
```bash
docker compose up --build

```



**¿Qué deberías ver?**
Verás los *logs* combinados en tu consola. El servidor iniciará, y 3 segundos después, el cliente se conectará para descargar la TD. El cliente forzará una calibración extrema en el servidor, lo que disparará matemáticamente la alerta de gas. Observarás cómo el servidor emite el evento y el cliente lo recibe y muestra en pantalla de forma automática.

Para detener la simulación y limpiar los contenedores temporales, simplemente presiona `Ctrl+C` en la terminal y luego limpia la red con:

```bash
docker compose down -v

```

