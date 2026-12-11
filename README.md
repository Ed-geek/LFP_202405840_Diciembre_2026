# Sistema de Análisis de Rendimiento Académico

**Estudiante:** Angel Eduardo Balcárcel Calderón
**Carnet:** 202405840
**Curso:** Lenguajes Formales y de Programación  

## 📖 Descripción del Proyecto
Aplicación de consola desarrollada en Python que lee archivos con formato `.lfp`, procesa datos académicos de estudiantes, cursos y notas, y genera reportes estadísticos en formato HTML. El sistema implementa lectura robusta de archivos con manejo de excepciones, relación de datos mediante diccionarios, cálculos estadísticos (promedio, mediana, desviación estándar) y algoritmos de ordenamiento (método burbuja).

## Sistema-analisis-rendimiento/
├── main.py                # Menú interactivo y flujo principal
├── archivos.py            # Lectura y validación de archivos .lfp
├── logica.py              # Procesamiento de datos y cálculos
├── reportes.py            # Generación de archivos HTML
├── clases/
│   ├── __init__.py
│   ├── estudiante.py      # Clase Estudiante
│   ├── curso.py           # Clase Curso
│   └── nota.py            # Clase Nota
├── estudiantes.lfp        # Archivo de entrada de estudiantes
├── cursos.lfp             # Archivo de entrada de cursos
├── notas.lfp              # Archivo de entrada de notas
├── img/                   # Capturas de pantalla para el README
└── reportes/              # Reportes HTML generados

## Requisitos
- Python 3.10 o superior (se usa la estructura `match`).
- Visual Studio Code

## Instrucciones de Ejecución
1. Clona el repositorio.
2. Abre una terminal en la carpeta `Practica1`.
3. Ejecuta el programa:
   ```bash
   python3 main.py
4. En la terminal se ejecutaría y mostraía el menú.
5. Carga los archivos de entrada y podrás generar los respectivos reportes de cada uno.


## Archivos de entrada
**estudiantes.lfp:** carnet, nombre, apellido
**cursos.lfp:** codigo, nombre, creditos, semestre
**notas.lfp:** carnet, codigo_curso, nota

