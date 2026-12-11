from reportes import reportes
import archivos
from logica import cargarEstudiantes, cargarCursos, cargarNotas, relacionarDatos
from logica import (cargarEstudiantes, cargarCursos, cargarNotas, relacionarDatos, calcular_estadisticas_por_curso) #reporte1
from logica import (cargarEstudiantes, cargarCursos, cargarNotas, 
                    relacionarDatos, calcular_estadisticas_por_curso,
                    calcular_rendimiento_por_estudiante) #reporte2
from logica import (cargarEstudiantes, cargarCursos, cargarNotas, 
                    relacionarDatos, calcular_estadisticas_por_curso,
                    calcular_rendimiento_por_estudiante, calcular_top10_cursos) #reporte3
from logica import (cargarEstudiantes, cargarCursos, cargarNotas, 
                    relacionarDatos, calcular_estadisticas_por_curso,
                    calcular_rendimiento_por_estudiante, calcular_top10_cursos,
                    calcular_reprobacion_por_curso) #reporte4


# Variables globales para guardar los datos cargados
estudiantes = []
cursos = []
notas = []
dict_estudiantes = {}
dict_cursos = {}
notas_por_curso = {}
notas_por_estudiante = {}

def main():
    global estudiantes, cursos, notas
    global dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante

    while True:
        print("\nSISTEMA DE ANÁLISIS DE RENDIMIENTO ACADÉMICO")
        print("1. Cargar archivo de estudiantes")
        print("2. Cargar archivo de cursos")
        print("3. Cargar archivo de notas")
        print("4. Generar Reporte: Estadísticas por Curso")
        print("5. Generar Reporte: Rendimiento por Estudiante")
        print("6. Generar Reporte: Top 10 cursos con mayor cantidad de estudiantes")
        print("7. Generar Reporte: Cursos con Mayor Reprobación")
        print("8. Salir")
        print("9. Mostrar datos cargados de cada archivo")

        entrada = input(">> ")

        match entrada:
            case "1":
                nombre_archivo = input("Ingresa el nombre del archivo de estudiantes (Enter para 'estudiantes.lfp'): ")
                if nombre_archivo == "":
                    nombre_archivo = "estudiantes.lfp"
                
                datos = archivos.leerArchivo(nombre_archivo, "estudiantes")
                estudiantes = cargarEstudiantes(datos)
                print(f"Se cargaron {len(estudiantes)} estudiantes.")
                dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante = relacionarDatos(estudiantes, cursos, notas)

            case "2":
                nombre_archivo = input("Ingresa el nombre del archivo de cursos (Enter para 'cursos.lfp'): ")
                if nombre_archivo == "":
                    nombre_archivo = "cursos.lfp"
                
                datos = archivos.leerArchivo(nombre_archivo, "cursos")
                cursos = cargarCursos(datos)
                print(f"Se cargaron {len(cursos)} cursos.")
                dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante = relacionarDatos(estudiantes, cursos, notas)

            case "3":
                nombre_archivo = input("Ingresa el nombre del archivo de notas (Enter para 'notas.lfp'): ")
                if nombre_archivo == "":
                    nombre_archivo = "notas.lfp"
                
                datos = archivos.leerArchivo(nombre_archivo, "notas")
                notas = cargarNotas(datos)
                print(f"Se cargaron {len(notas)} notas.")
                dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante = relacionarDatos(estudiantes, cursos, notas)

            case "4":
                if len(notas) == 0 or len(cursos) == 0:
                    print("Primero debes cargar los archivos de notas y cursos.")
                else:
                    # 1. Calculamos las estadísticas
                    datos = calcular_estadisticas_por_curso(notas_por_curso, dict_cursos)
                    # 2. Generamos el HTML
                    reportes.generar_reporte_estadisticas(datos)

            case "5":
                if len(notas) == 0 or len(estudiantes) == 0 or len(cursos) == 0:
                    print("Primero debes cargar los archivos de estudiantes, cursos y notas.")
                else:
                    datos = calcular_rendimiento_por_estudiante(notas_por_estudiante, dict_estudiantes, dict_cursos)
                    reportes.generar_reporte_estudiantes(datos)

            case "6":
                if len(notas) == 0 or len(cursos) == 0:
                    print("Primero debes cargar los archivos de notas y cursos.")
                else:
                    datos = calcular_top10_cursos(notas_por_curso, dict_cursos)
                    reportes.generar_reporte_top10(datos)

            case "7":
                if len(notas) == 0 or len(cursos) == 0:
                    print("Primero debes cargar los archivos de notas y cursos.")
                else:
                    datos = calcular_reprobacion_por_curso(notas_por_curso, dict_cursos)
                    reportes.generar_reporte_reprobacion(datos)

            case "8":
                print("Ha salido del programa.")
                break

            case "9":
                print("\n--- Estudiantes ---")
                for e in estudiantes:
                    e.imprimirDatos()
                print("\n--- Cursos ---")
                for c in cursos:
                    c.imprimirDatos()
                print("\n--- Notas ---")
                for n in notas:
                    n.imprimirDatos()

            case _:
                print("Opción no válida. Intenta de nuevo.")

if __name__ == "__main__":
    main()