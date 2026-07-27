import asyncio
from wotpy.wot.servient import Servient

async def main():
    """
    Inicializa un cliente WoT (Consumed Thing) para descubrir la TD, leer propiedades, 
    invocar acciones y suscribirse a los eventos de un dispositivo remoto.
    """

    print("Esperando 3 segundos a que el nodo encienda")
    await asyncio.sleep(3) 

    servient = Servient(catalogue_port=None)
    wot = await servient.start()

    #URL donde la exposed thing publicó su td
    td_url = "http://node:9090/urn:dev:mac:gas-sensor-001"
    print(f"Obteniendo TD desde: {td_url}")

    #Leemos la td y creamos el objeto remoto
    consumed_thing = await wot.consume_from_url(td_url)
    print(f"Conectado al dispositivo: {consumed_thing.title}")
    

    #suscripción al evento de alerta de gas
    def on_alert_received(event):
        """
        Función de retrollamada (callback) ejecutada automáticamente al recibir 
        un evento remoto 'gasAlert' mediante el patrón Observador.

        Args:
            evento: Objeto inyectado por la librería que contiene los metadatos y el payload (.data).
        """

        print(f"[ALERTA RECIBIDA DESDE EL NODO]: {event.data}")

    #Nos suscribimos al evento de alerta de gas y le pasamos la función que manejará los mensajes
    suscription = consumed_thing.on_event("gasAlert").subscribe(on_alert_received)

    #Leemos la propiedad de gasLevel
    gas_level = await consumed_thing.read_property("gasLevel")
    print(f"Nivel de gas actual: {gas_level} ppm")

    #Invocamos la acción de calibración con un factor de 3
    calibration_factor = 3.0
    print(f"Invocando acción de calibración con factor: {calibration_factor}")
    await consumed_thing.invoke_action("calibrate", calibration_factor) 

    #Verificamos la calibración
    gas_level_after_calibration = await consumed_thing.read_property("gasLevel")
    print(f"Nivel de gas después de calibración: {gas_level_after_calibration} ppm")

    #esperamos 5 segundos sin hacer nada para darle tiempo al servidor a enviar los eventos de alerta si el nivel de gas supera los 120 ppm
    print("Esperando 5 segundos para recibir posibles alertas de gas...")
    await asyncio.sleep(5)

    #limpiamos y cerramos

    print("Desconectando y cerrando cliente")
    suscription.dispose()  # Cancelar la suscripción
    await servient.shutdown()

if __name__ == "__main__":
    asyncio.run(main())