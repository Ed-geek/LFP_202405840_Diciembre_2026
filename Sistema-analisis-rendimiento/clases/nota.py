class Nota:
    def __init__(self, codigo_curso: str, carnet: str, nota: float, ciclo: str, anio: int):
        self.codigo_curso = codigo_curso
        self.carnet = carnet
        self.nota = nota
        self.ciclo = ciclo
        self.anio = anio

    def imprimirDatos(self):
        print(f"Nota: Curso: {self.codigo_curso}, Carnet: {self.carnet}, Nota: {self.nota}, Ciclo: {self.ciclo}, Año: {self.anio}")