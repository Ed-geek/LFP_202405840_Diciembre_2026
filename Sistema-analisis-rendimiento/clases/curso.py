class Curso:
    def __init__(self, codigo: str, nombre: str, creditos: int, semestre: int):
        self.codigo = codigo
        self.nombre = nombre
        self.creditos = creditos
        self.semestre = semestre

    def imprimirDatos(self):
        print(f"Curso: {self.nombre} ({self.codigo}) - Créditos: {self.creditos}, Semestre: {self.semestre}")