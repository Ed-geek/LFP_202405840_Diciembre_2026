class Nota:
    def __init__(self, carnet: str, codigo_curso: str, nota: float, ciclo: str, anio: int):
        self.carnet = carnet
        self.codigo_curso = codigo_curso
        self.nota = nota
        self.ciclo = ciclo
        self.anio = anio

    def imprimirDatos(self):
        print(f"Nota: Curso {self.codigo_curso}, Carnet {self.carnet}, Nota {self.nota}, Ciclo {self.ciclo}, Año {self.anio}")