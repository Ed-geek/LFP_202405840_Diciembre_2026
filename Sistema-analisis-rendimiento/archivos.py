# Excepción personalizada para errores de formato
class ErrorFormatoArchivo(Exception):
    pass


    def leerArchivo(nombreArchivo, tipo):
        """
        Lee un archivo .lfp y devuelve una lista de listas con los campos ya convertidos.
        
        tipo: "estudiantes", "cursos" o "notas"
        """
        datos = []

        # Definimos cuántos campos esperamos y qué tipo tiene cada uno
        if tipo == "estudiantes":
            campos_esperados = 3
            tipos = [str, str, str]          # carnet, nombre, apellido
        elif tipo == "cursos":
            campos_esperados = 4
            tipos = [str, str, int, int]     # codigo, nombre, creditos, semestre
        elif tipo == "notas":
            campos_esperados = 5
            tipos = [str, str, float, str, int]  # codigo curso, carnet, nota, ciclo, anio
        else:
            print(f"❌ Tipo de archivo desconocido: {tipo}")
            return datos

        try:
            with open(nombreArchivo, 'r', encoding='utf-8') as archivo:
                contenido = archivo.read()   # Leemos todo el archivo de una vez
        except FileNotFoundError:
            print(f"No se encontró el archivo: {nombreArchivo}")
            return datos
        except Exception as e:
            print(f"Error al abrir {nombreArchivo}: {e}")
            return datos

        # Separamos por saltos de línea
        filas = contenido.split('\n')

        numero_linea = 0
        for fila in filas:
            numero_linea += 1
            fila = fila.strip()
            if fila == '':
                continue  # Ignoramos líneas vacías

            try:
                # Separamos por comas
                campos = fila.split(',')

                # Validamos cantidad de campos
                if len(campos) != campos_esperados:
                    raise ErrorFormatoArchivo(
                        f"se esperaban {campos_esperados} campos, se encontraron {len(campos)}"
                    )

                # Limpiamos y convertimos cada campo
                fila_convertida = []
                for i, campo in enumerate(campos):
                    campo_limpio = campo.strip()
                    try:
                        valor = tipos[i](campo_limpio)
                        fila_convertida.append(valor)
                    except ValueError:
                        raise ErrorFormatoArchivo(
                            f"el campo '{campo_limpio}' no es válido como {tipos[i].__name__}"
                        )

                datos.append(fila_convertida)

            except ErrorFormatoArchivo as e:
                print(f"Advertencia en {nombreArchivo}, línea {numero_linea}: {e}. Se omite la línea.")

        return datos