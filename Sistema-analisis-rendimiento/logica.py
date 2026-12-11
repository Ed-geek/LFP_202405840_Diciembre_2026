import math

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
    notas = []
    for fila in datos:
        carnet, codigo_curso, nota, ciclo, anio = fila
        notas.append(Nota(carnet, codigo_curso, nota, ciclo, anio))
    return notas

def relacionarDatos(estudiantes, cursos, notas):
    """
    Crea diccionarios para acceder rápidamente a estudiantes y cursos por su ID.
    También agrupa las notas por curso y por estudiante.
    Retorna una tupla con los diccionarios.
    """
    #Diccionario de estudiantes: carnet -> objeto Estudiante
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

#OPERACIONES MATEMÁTICAS - REPORTE 1
def calcular_promedio(lista_notas):
    if len(lista_notas) == 0:
        return 0
    return sum(lista_notas) / len(lista_notas)

def calcular_mediana(lista_notas):
    """Ordena las notas y busca el valor del medio."""
    if len(lista_notas) == 0:
        return 0
    
    #Hacemos una copia ordenada para no modificar la lista original
    notas_ordenadas = sorted(lista_notas)
    n = len(notas_ordenadas)
    
    if n % 2 == 1:  # Si es impar (el residuo de dividir entre 2 es 1)
        #Tomamos el del medio
        return notas_ordenadas[n // 2]
    else:           # Si es par
        #Tomamos los dos del medio, los sumamos y dividimos entre 2
        medio1 = notas_ordenadas[(n // 2) - 1]
        medio2 = notas_ordenadas[n // 2]
        return (medio1 + medio2) / 2

def calcular_desviacion_estandar(lista_notas):
    """Calcula qué tan lejos están las notas del promedio."""
    if len(lista_notas) == 0:
        return 0
    
    promedio = calcular_promedio(lista_notas)
    suma_cuadrados = 0
    
    for nota in lista_notas:
        #Diferencia entre la nota y el promedio, elevada al cuadrado
        diferencia = nota - promedio
        suma_cuadrados += diferencia ** 2
    
    #Dividimos entre la cantidad y sacamos raíz cuadrada
    varianza = suma_cuadrados / len(lista_notas)
    return math.sqrt(varianza)

def calcular_estadisticas_por_curso(notas_por_curso, dict_cursos):
    """
    Prepara los datos del Reporte 1.
    Retorna una lista de diccionarios con la info de cada curso.
    """
    reporte = []
    
    #Recorremos el diccionario de notas_por_curso
    for codigo_curso, lista_notas_obj in notas_por_curso.items():
        #Extraemos solo los números de las notas
        notas_numeros = []
        for nota_obj in lista_notas_obj:
            notas_numeros.append(nota_obj.nota)
        
        #Buscamos el nombre del curso en el diccionario de cursos
        nombre_curso = "Desconocido"
        if codigo_curso in dict_cursos:
            nombre_curso = dict_cursos[codigo_curso].nombre
        
        #Calculamos las estadísticas
        estadisticas = {
            "codigo": codigo_curso,
            "nombre": nombre_curso,
            "cantidad_estudiantes": len(notas_numeros),
            "promedio": calcular_promedio(notas_numeros),
            "maxima": max(notas_numeros),
            "minima": min(notas_numeros),
            "desviacion": calcular_desviacion_estandar(notas_numeros),
            "mediana": calcular_mediana(notas_numeros)
        }
        reporte.append(estadisticas)
    
    return reporte

#REPORTE 2
def calcular_rendimiento_por_estudiante(notas_por_estudiante, dict_estudiantes, dict_cursos):
    """
    Prepara los datos del Reporte 2
    Retorna una lista de diccionarios con el rendimiento de cada estudiante.
    """
    reporte = []
    
    #Recorremos el diccionario que agrupa las notas por carnet
    for carnet, lista_notas_obj in notas_por_estudiante.items():
        nombre_completo = "Desconocido"
        if carnet in dict_estudiantes:
            est = dict_estudiantes[carnet]
            nombre_completo = f"{est.nombre} {est.apellido}"
        
        #Extraer solo los números de las notas y calcular el promedio
        notas_numeros = []
        for nota_obj in lista_notas_obj:
            notas_numeros.append(nota_obj.nota)
        
        promedio = calcular_promedio(notas_numeros)
        
        #Contar aprobados y reprobados, y sumar créditos
        aprobados = 0
        reprobados = 0
        creditos_acumulados = 0
        
        for nota_obj in lista_notas_obj:
            if nota_obj.nota >= 61:
                aprobados += 1
                #Si aprobó, buscamos los créditos de ese curso y los sumamos
                if nota_obj.codigo_curso in dict_cursos:
                    creditos_acumulados += dict_cursos[nota_obj.codigo_curso].creditos
            else:
                reprobados += 1
        
        #Guardar los datos en un diccionario
        datos_estudiante = {
            "carnet": carnet,
            "nombre": nombre_completo,
            "promedio": promedio,
            "aprobados": aprobados,
            "reprobados": reprobados,
            "creditos": creditos_acumulados
        }
        reporte.append(datos_estudiante)
    
    # Ordenamos la lista alfabéticamente por nombre para que se vea mejor
    # Usamos una función lambda (función pequeña de una línea) para ordenar
    reporte.sort(key=lambda x: x["nombre"])
    
    return reporte

#Generar el top 10 - REPORTE 3
def calcular_top10_cursos(notas_por_curso, dict_cursos):
    """
    Cuenta estudiantes únicos por curso y devuelve los 10 primeros ordenados de mayor a menor.
    """
    #Contar estudiantes únicos por curso
    #Usamos un diccionario: codigo_curso -> conjunto (set) de carnets
    #Un set no permite duplicados, así que si un carnet se repite, no se suma dos veces.
    estudiantes_por_curso = {}

    #Agrega todos los cursos del pensum, inclusive si no tienen notas, para que aparezcan con 0 estudiantes
    for codigo_curso in dict_cursos:
        estudiantes_por_curso[codigo_curso] = set()
    
    for codigo_curso, lista_notas_obj in notas_por_curso.items():
        if codigo_curso not in estudiantes_por_curso:
            estudiantes_por_curso[codigo_curso] = set()
        
        for nota_obj in lista_notas_obj:
            estudiantes_por_curso[codigo_curso].add(nota_obj.carnet)
    
    #Convertir a una lista de diccionarios para poder ordenar
    lista_cursos = []
    for codigo_curso, conjunto_carnets in estudiantes_por_curso.items():
        nombre = "Desconocido"
        if codigo_curso in dict_cursos:
            nombre = dict_cursos[codigo_curso].nombre
        
        lista_cursos.append({
            "codigo": codigo_curso,
            "nombre": nombre,
            "cantidad": len(conjunto_carnets)  # len() de un set nos da la cantidad de elementos únicos
        })
    
    #Ordenar de mayor a menor usando el método burbuja 
    n = len(lista_cursos)
    for i in range(n):
        #para saber si hubo algún cambio en esta pasada
        cambio = False
        
        #Recorremos la lista hasta n-i-1 porque los últimos i ya están ordenados
        for j in range(0, n - i - 1):
            #Si el actual es menor que el siguiente, los intercambiamos
            # queremos de mayor a menor, por eso usamos <
            if lista_cursos[j]["cantidad"] < lista_cursos[j + 1]["cantidad"]:
                # Intercambio usando una variable temporal
                temp = lista_cursos[j]
                lista_cursos[j] = lista_cursos[j + 1]
                lista_cursos[j + 1] = temp
                cambio = True
        
            if not cambio:
                break
    
    #Devolver solo los primeros 10 (o menos si hay menos cursos)
    return lista_cursos[:10]

#REPORTE 4
def calcular_reprobacion_por_curso(notas_por_curso, dict_cursos):
    """
    Calcula el porcentaje de reprobación por curso y los ordena de mayor a menor.
    """
    lista_cursos = []
    
    #Recorremos las notas agrupadas por curso
    for codigo_curso, lista_notas_obj in notas_por_curso.items():
        total_estudiantes = len(lista_notas_obj)
        
        #Si por alguna razón el curso no tiene notas, lo saltamos para evitar división por cero
        if total_estudiantes == 0:
            continue
            
        aprobados = 0
        reprobados = 0
        
        #Contamos aprobados y reprobados
        for nota_obj in lista_notas_obj:
            if nota_obj.nota >= 61:
                aprobados += 1
            else:
                reprobados += 1
                
        #Calculamos el porcentaje
        # (reprobados / total) * 100
        porcentaje = (reprobados / total_estudiantes) * 100
        
        #Buscamos el nombre del curso
        nombre = "Desconocido"
        if codigo_curso in dict_cursos:
            nombre = dict_cursos[codigo_curso].nombre
            
        #Guardamos todo en un diccionario
        lista_cursos.append({
            "codigo": codigo_curso,
            "nombre": nombre,
            "total": total_estudiantes,
            "aprobados": aprobados,
            "reprobados": reprobados,
            "porcentaje": porcentaje
        })
        
    #Ordenar de MAYOR a MENOR porcentaje usando el método burbuja
    n = len(lista_cursos)
    for i in range(n):
        cambio = False
        for j in range(0, n - i - 1):
            #Comparamos el porcentaje actual con el siguiente
            #Si el actual es MENOR que el siguiente, los intercambiamos
            if lista_cursos[j]["porcentaje"] < lista_cursos[j + 1]["porcentaje"]:
                temp = lista_cursos[j]
                lista_cursos[j] = lista_cursos[j + 1]
                lista_cursos[j + 1] = temp
                cambio = True
                
        if not cambio:
            break
            
    return lista_cursos