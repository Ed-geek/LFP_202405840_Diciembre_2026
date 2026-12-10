import archivos
from logica import cargarEstudiantes, cargarCursos, cargarNotas, relacionarDatos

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
        print("9. [Prueba] Mostrar datos cargados")

        entrada = input(">> ")

        match entrada:
            case "1":
                datos = archivos.leerArchivo("estudiantes.lfp", "estudiantes")
                estudiantes = cargarEstudiantes(datos)
                print(f"Se cargaron {len(estudiantes)} estudiantes.")
                # Relacionamos de nuevo por si ya había otros datos
                dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante = relacionarDatos(estudiantes, cursos, notas)

            case "2":
                datos = archivos.leerArchivo("cursos.lfp", "cursos")
                cursos = cargarCursos(datos)
                print(f"Se cargaron {len(cursos)} cursos.")
                dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante = relacionarDatos(estudiantes, cursos, notas)

            case "3":
                datos = archivos.leerArchivo("notas.lfp", "notas")
                notas = cargarNotas(datos)
                print(f"Se cargaron {len(notas)} notas.")
                dict_estudiantes, dict_cursos, notas_por_curso, notas_por_estudiante = relacionarDatos(estudiantes, cursos, notas)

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