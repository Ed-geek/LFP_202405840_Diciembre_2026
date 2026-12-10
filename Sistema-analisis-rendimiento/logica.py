from clases.estudiante import Estudiante
from clases.curso import Curso
from clases.nota import Nota

def cargarEstudiantes(datos):
    """Convierte una lista de listas en una lista de objetos Estudiante."""
    estudiantes = []
    for fila in datos:
        carnet, nombre, apellido = fila
        estudiantes.append(Estudiante(carnet, nombre, apellido))
    return estudiantes

def cargarCursos(datos):
    """Convierte una lista de listas en una lista de objetos Curso."""
    cursos = []
    for fila in datos:
        codigo, nombre, creditos, semestre = fila
        cursos.append(Curso(codigo, nombre, creditos, semestre))
    return cursos

def cargarNotas(datos):
    """Convierte una lista de listas en una lista de objetos Nota."""
    notas = []
    for fila in datos:
        codigo_curso, carnet, nota, ciclo, anio = fila
        notas.append(Nota(codigo_curso, carnet, nota, ciclo, anio))
    return notas

def relacionarDatos(estudiantes, cursos, notas):
    """
    Crea diccionarios para acceder rápidamente a estudiantes y cursos por su ID.
    También agrupa las notas por curso y por estudiante.
    Retorna una tupla con los diccionarios.
    """
    # Diccionario de estudiantes: carnet -> objeto Estudiante
    dict_estudiantes = {}
    for est in estudiantes:
        dict_estudiantes[est.carnet] = est

    # Diccionario de cursos: codigo -> objeto Curso
    dict_cursos = {}
    for cur in cursos:
        dict_cursos[cur.codigo] = cur

    # Diccionario de notas por curso: codigo_curso -> lista de objetos Nota
    notas_por_curso = {}
    for nota in notas:
        if nota.codigo_curso not in notas_por_curso:
            notas_por_curso[nota.codigo_curso] = []
        notas_por_curso[nota.codigo_curso].append(nota)

    # Diccionario de notas por estudiante: carnet -> lista de objetos Nota
    notas_por_estudiante = {}
    for nota in notas:
        if nota.carnet not in notas_por_estudiante:
            notas_por_estudiante[nota.carnet] = []
        notas_por_estudiante[nota.carnet].append(nota)

    return dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante