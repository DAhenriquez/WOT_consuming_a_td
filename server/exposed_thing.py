#Convierte el sensor simulado de sensor_core.py en un dispositivo visible en la red

import asyncio
from wotpy.wot.servient import Servient
from sensor_core import SimulatorGasNode
import json
from wotpy.protocols.http.server import HTTPServer


#Definimos qué es y qué hace el dispositivo (Thing Description)
td_dict = {
    "@context": "https://www.w3.org/2019/wot/td/v1",
    "id": "urn:dev:mac:gas-sensor-001",
    "title": "gassensorsimulator",
    "description": "Nodo simulado de monitoreo de gases",
    "securityDefinitions": {
        "nosec_sc": {
            "scheme": "nosec"
        }
    },
    "security": ["nosec_sc"],
    "properties": {
        "gasLevel": {
            "type": "number",
            "description": "Nivel actual de gas en ppm",
            "readOnly": True
        }
    },
    "actions": {
        "calibrate": {
            "description": "Ajusta el factor multiplicador de la calibración",
            "input": {
                "type": "number",
                "minimum": 0.1,
                "maximum": 5.0
            }
        }
    },
    "events": {
        "gasAlert":{
            "description": "Alerta disparada cuando el nivel de gas supera los 120 ppm",
            "data":{
                "type":"string"
            }
        }
    }
}

async def main():
    """
    Inicializa el servidor WoT (Servient), define el modelo del dispositivo (Exposed Thing) 
    y expone sus propiedades, acciones y eventos a la red local.
    """
    sensor = SimulatorGasNode()

    #creamos el servidor http (puerto 8080)
    http_server = HTTPServer(port=8080)

    #Iniciamos le servidor de wotpy (Servient) y le agregamos el servidor
    servient = Servient(hostname="node")
    servient.add_server(http_server)


    wot = await servient.start()

    #creamos el dispositivo virtual usando la thing description
    #transformamos a json la thing description para que wotpy pueda interpretarla
    exposed_thing = wot.produce(json.dumps(td_dict))
    #retorna una instancia de ExposedThing

    #conectamos la red a nuestro simulador local
    async def read_gas_handler():
        """
        Manejador (handler) para la propiedad 'gasLevel'.
        Se ejecuta cada vez que un cliente realiza un GET a la propiedad.

        Returns:
            float: Lectura actual de gas en ppm proveniente del núcleo del sensor.
        """
        return sensor.read_sensor_data()

    async def calibrate_handler(input_data):
        """
        Manejador para la acción 'calibrate'. Extrae el *payload* y ajusta el sensor.

        Args:
            input_data (dict o float): Datos de entrada empaquetados por wotpy desde el POST HTTP.

        Returns:
            dict: Estado de la operación y el nuevo factor aplicado.
        """

        # Si wotpy nos entrega un diccionario (ej: {"input": 1.5}), extraemos el número
        if isinstance(input_data, dict):
            # Buscamos la clave 'input', si por alguna razón no viene, usamos 1.0 por defecto
            factor = input_data.get("input", 1.0)
        else:
            # Si ya venía como número (por ejemplo, si usamos otro protocolo a futuro)
            factor = input_data
            
        # Nos aseguramos de forzarlo a formato float (decimal) por seguridad matemática
        factor = float(factor)
        
        sensor.update_calibration_matrix(factor)
        return {"status": "calibrado", "nuevo_factor": factor}


    #Tarea en segundo plano para vigilar el gas
    async def monitor_gas():
        """
        Tarea asíncrona en segundo plano. Monitorea continuamente el nivel de gas 
        y emite un evento 'gasAlert' a los suscriptores si se supera el umbral crítico.
        """
        while True:
            nivel = sensor.read_sensor_data()
            if nivel > 500:
                print(f"[Alerta Local] Gas en nivel {nivel} ppm. Emitiendo evento a los sucriptores...")
                #Emitimos el evento a cualquiera que esté escuchando
                exposed_thing.emit_event("gasAlert", f"¡Peligro! Nivel crítico alcanzado: {nivel} ppm")

            await asyncio.sleep(2)  # revisa cada 2 segundos antes de la siguiente lectura    

    #conectamos los handlers a las propiedades y acciones del dispositivo
    exposed_thing.set_property_read_handler("gasLevel", read_gas_handler)
    exposed_thing.set_action_handler("calibrate", calibrate_handler)

    #Iniciamos la tarea de monitoreo en segundo plano
    asyncio.create_task(monitor_gas())

    #Exponemos el dispositivo a la red para que otros los encuentren
    exposed_thing.expose()

    print("Dispositivo corriendo. TD expuesta en: http://127.0.0.1:9090/urn:dev:mac:gas-sensor-001")
    await asyncio.Event().wait()  # Mantener el programa corriendo

if __name__ == "__main__":
    asyncio.run(main())