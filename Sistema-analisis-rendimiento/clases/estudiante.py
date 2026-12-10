class Estudiante:
    def __init__(self, carnet:str, nombre: str, apellido:str):
        self.carnet = carnet
        self.nombre = nombre
        self.apellido = apellido

    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

    def imprimirDatos(self):
        print(f"Estudiante: {self.nombre_completo()} - Carnet: {self.carnet}")