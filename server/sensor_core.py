import numpy as np

class SimulatorGasNode:
    """
    Simula un nodo de hardware de sensores de gas utilizando operaciones de álgebra lineal.
    Independiente de la capa de red.
    """
    
    def __init__(self):
        """
        Inicializa el simulador creando una matriz de calibración de identidad (3x3)
        que representa el estado base de tres sensores crudos.
        """
        self.matriz_calibracion = np.eye(3) 

    def read_sensor_data(self) -> float:
        """
        Genera lecturas simuladas de gas y aplica la matriz de calibración.

        Returns:
            float: Nivel de gas promediado y compensado en ppm (partes por millón), 
                   redondeado a dos decimales.
        """
        lecturas_crudas = np.random.rand(3)
        senales_calibradas = np.dot(lecturas_crudas, self.matriz_calibracion)
        nivel_ppm = np.mean(senales_calibradas) * 100 
        return round(nivel_ppm, 2)

    def update_calibration_matrix(self, factor: float):
        """
        Actualiza el factor multiplicador de la matriz de calibración en caliente.

        Args:
            factor (float): El nuevo valor multiplicador a aplicar sobre la matriz identidad.
        """
        self.matriz_calibracion = np.eye(3) * factor