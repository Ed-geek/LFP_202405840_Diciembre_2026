import os

def crear_carpeta_reportes():
    """Crea la carpeta 'reportes' si no existe."""
    if not os.path.exists("reportes"):
        os.makedirs("reportes")

#REPORTE 1
def generar_reporte_estadisticas(datos_reporte, nombre_archivo="reportes/reporte_estadisticas.html"):
    """
    Recibe una lista de diccionarios con las estadísticas de los cursos
    y genera un archivo HTML.
    """
    crear_carpeta_reportes()

    # HTML
    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Estadísticas por Curso</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #eef2f5; padding: 40px 20px; color: #333; }
            .container { max-width: 1100px; margin: 0 auto; background: #ffffff; padding: 30px; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); }
            h1 { text-align: center; color: #2c3e50; margin-bottom: 25px; font-size: 26px; border-bottom: 2px solid #eaeaea; padding-bottom: 15px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 14px 15px; text-align: center; border-bottom: 1px solid #e0e0e0; }
            th { background-color: #27ae60; color: white; font-weight: 600; text-transform: uppercase; font-size: 13px; letter-spacing: 0.5px; }
            tr:nth-child(even) { background-color: #f9fbfd; }
            tr:hover { background-color: #eafaf1; transition: background-color 0.2s; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Reporte 1: Estadísticas Generales por Curso</h1>
            <table>
                <tr>
                    <th>Código</th>
                    <th>Nombre del Curso</th>
                    <th>Cant. Estudiantes</th>
                    <th>Promedio</th>
                    <th>Nota Máxima</th>
                    <th>Nota Mínima</th>
                    <th>Desviación Est.</th>
                    <th>Mediana</th>
                </tr>
    """

    #Recorremos los datos y creamos una fila <tr> por cada curso
    for fila in datos_reporte:
        #Usamos f-strings para inyectar las variables y formatear a 2 decimales (: .2f)
        html += f"""
                <tr>
                    <td>{fila['codigo']}</td>
                    <td>{fila['nombre']}</td>
                    <td>{fila['cantidad_estudiantes']}</td>
                    <td>{fila['promedio']:.2f}</td>
                    <td>{fila['maxima']:.2f}</td>
                    <td>{fila['minima']:.2f}</td>
                    <td>{fila['desviacion']:.2f}</td>
                    <td>{fila['mediana']:.2f}</td>
                </tr>
        """

    html += """
            </table>
        </div>
    </body>
    </html>
    """

    #Guardamos el archivo
    try:
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(html)
        print(f"Reporte generado correctamente en: {nombre_archivo}")
    except Exception as e:
        print(f"Error al guardar el reporte: {e}")


#REPORTE 2
def generar_reporte_estudiantes(datos_reporte, nombre_archivo="reportes/reporte_estudiantes.html"):
    """
    Recibe una lista de diccionarios con el rendimiento de los estudiantes
    y genera un archivo HTML.
    """
    crear_carpeta_reportes()

    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Rendimiento por Estudiante</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #eef2f5; padding: 40px 20px; color: #333; }
            .container { max-width: 1100px; margin: 0 auto; background: #ffffff; padding: 30px; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); }
            h1 { text-align: center; color: #2c3e50; margin-bottom: 25px; font-size: 26px; border-bottom: 2px solid #eaeaea; padding-bottom: 15px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 14px 15px; text-align: center; border-bottom: 1px solid #e0e0e0; }
            th { background-color: #2980b9; color: white; font-weight: 600; text-transform: uppercase; font-size: 13px; letter-spacing: 0.5px; }
            tr:nth-child(even) { background-color: #f9fbfd; }
            tr:hover { background-color: #eaf2f8; transition: background-color 0.2s; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Reporte 2: Rendimiento por Estudiante</h1>
            <table>
                <tr>
                    <th>Carnet</th>
                    <th>Nombre Completo</th>
                    <th>Promedio General</th>
                    <th>Cursos Aprobados</th>
                    <th>Cursos Reprobados</th>
                    <th>Créditos Acumulados</th>
                </tr>
    """

    for fila in datos_reporte:
        html += f"""
                <tr>
                    <td>{fila['carnet']}</td>
                    <td>{fila['nombre']}</td>
                    <td>{fila['promedio']:.2f}</td>
                    <td>{fila['aprobados']}</td>
                    <td>{fila['reprobados']}</td>
                    <td>{fila['creditos']}</td>
                </tr>
        """

    html += """
            </table>
        </div>
    </body>
    </html>
    """

    try:
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(html)
        print(f"Reporte generado correctamente en: {nombre_archivo}")
    except Exception as e:
        print(f"Error al guardar el reporte: {e}")


#REPORTE 3
def generar_reporte_top10(datos_reporte, nombre_archivo="reportes/reporte_top10.html"):
 
    crear_carpeta_reportes()

    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Top 10 Cursos con Más Estudiantes</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #eef2f5; padding: 40px 20px; color: #333; }
            .container { max-width: 1100px; margin: 0 auto; background: #ffffff; padding: 30px; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); }
            h1 { text-align: center; color: #2c3e50; margin-bottom: 25px; font-size: 26px; border-bottom: 2px solid #eaeaea; padding-bottom: 15px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 14px 15px; text-align: center; border-bottom: 1px solid #e0e0e0; }
            th { background-color: #d35400; color: white; font-weight: 600; text-transform: uppercase; font-size: 13px; letter-spacing: 0.5px; }
            tr:nth-child(even) { background-color: #f9fbfd; }
            tr:hover { background-color: #fdf2e9; transition: background-color 0.2s; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Reporte 3: Top 10 Cursos con Mayor Cantidad de Estudiantes</h1>
            <table>
                <tr>
                    <th>Posición</th>
                    <th>Código</th>
                    <th>Nombre del Curso</th>
                    <th>Cantidad de Estudiantes</th>
                </tr>
    """

    # enumerate() nos da el índice (0, 1, 2...) y el elemento.
    # Sumamos 1 al índice para que la posición empiece en 1.
    for posicion, fila in enumerate(datos_reporte, start=1):
        html += f"""
                <tr>
                    <td>{posicion}</td>
                    <td>{fila['codigo']}</td>
                    <td>{fila['nombre']}</td>
                    <td>{fila['cantidad']}</td>
                </tr>
        """

    html += """
            </table>
        </div>
    </body>
    </html>
    """

    try:
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(html)
        print(f"Reporte generado correctamente en: {nombre_archivo}")
    except Exception as e:
        print(f"Error al guardar el reporte: {e}")

#Reporte 4
def generar_reporte_reprobacion(datos_reporte, nombre_archivo="reportes/reporte_reprobacion.html"):
    """
    Recibe la lista de cursos ordenados por reprobación y genera un archivo HTML.
    """
    crear_carpeta_reportes()

    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Cursos con Mayor Índice de Reprobación</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #eef2f5; padding: 40px 20px; color: #333; }
            .container { max-width: 1100px; margin: 0 auto; background: #ffffff; padding: 30px; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); }
            h1 { text-align: center; color: #2c3e50; margin-bottom: 25px; font-size: 26px; border-bottom: 2px solid #eaeaea; padding-bottom: 15px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 14px 15px; text-align: center; border-bottom: 1px solid #e0e0e0; }
            th { background-color: #c0392b; color: white; font-weight: 600; text-transform: uppercase; font-size: 13px; letter-spacing: 0.5px; }
            tr:nth-child(even) { background-color: #f9fbfd; }
            tr:hover { background-color: #fdedec; transition: background-color 0.2s; }
            .alto { color: #c0392b; font-weight: bold; background-color: #fadbd8; padding: 5px 10px; border-radius: 5px; display: inline-block; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Reporte 4: Cursos con mayor Índice de reprobación</h1>
            <table>
                <tr>
                    <th>Código</th>
                    <th>Nombre del Curso</th>
                    <th>Total Estudiantes</th>
                    <th>Aprobados</th>
                    <th>Reprobados</th>
                    <th>% Reprobación</th>
                </tr>
    """

    for fila in datos_reporte:
        #Si el porcentaje es mayor a 50, le ponemos la clase "alto" para que se vea rojo
        clase_porcentaje = ""
        if fila['porcentaje'] > 50:
            clase_porcentaje = 'class="alto"'
            
        html += f"""
                <tr>
                    <td>{fila['codigo']}</td>
                    <td>{fila['nombre']}</td>
                    <td>{fila['total']}</td>
                    <td>{fila['aprobados']}</td>
                    <td>{fila['reprobados']}</td>
                    <td><span {clase_porcentaje}>{fila['porcentaje']:.2f}%</span></td>
                </tr>
        """

    html += """
            </table>
        </div>
    </body>
    </html>
    """

    try:
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(html)
        print(f"Reporte generado correctamente en: {nombre_archivo}")
    except Exception as e:
        print(f"Error al guardar el reporte: {e}")