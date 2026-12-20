from .tokens import (
    Token,
    LLAVE_ABRE, LLAVE_CIERRA,
    CORCHETE_ABRE, CORCHETE_CIERRA,
    DOS_PUNTOS, PUNTO_Y_COMA, COMA,
    TEXTO, NUMERO, IDENTIFICADOR, EOF,
)


class ErrorLexico:
    """Representa un error detectado por el analizador léxico."""

    categoria = "LEXICO"   


    def __init__(self, descripcion, fila, columna, lexema=""):
        self.descripcion = descripcion
        self.fila = fila
        self.columna = columna
        self.lexema = lexema

    def __repr__(self):
        return (f"ErrorLexico({self.descripcion!r}, "
                f"fila={self.fila}, col={self.columna})")


def analizar_lson(texto):
    """
    Recorre el texto LSON con el AFD.
    Devuelve una tupla (tokens, errores).
    """
    tokens = []
    errores = []

    i = 0           # índice actual dentro del texto
    fila = 1        # fila actual (1-indexada)
    columna = 1     # columna actual (1-indexada)
    n = len(texto)

    while i < n:
        c = texto[i]
        # Espacios en blanco: no son tokens, solo avanzan posición.
        if c == '\n':
            i += 1
            fila += 1
            columna = 1
            continue
        if c in ' \t\r':
            i += 1
            columna += 1
            continue

        #Guardamos dónde EMPIEZA el token (así lo pide el reporte).
        inicio_fila = fila
        inicio_columna = columna

        # Tokens de un solo carácter: transición directa a aceptación.
        if c == '{':
            tokens.append(Token(LLAVE_ABRE, c, inicio_fila, inicio_columna))
            i += 1
            columna += 1
            continue
        if c == '}':
            tokens.append(Token(LLAVE_CIERRA, c, inicio_fila, inicio_columna))
            i += 1
            columna += 1
            continue
        if c == '[':
            tokens.append(Token(CORCHETE_ABRE, c, inicio_fila, inicio_columna))
            i += 1
            columna += 1
            continue
        if c == ']':
            tokens.append(Token(CORCHETE_CIERRA, c, inicio_fila, inicio_columna))
            i += 1
            columna += 1
            continue
        if c == ':':
            tokens.append(Token(DOS_PUNTOS, c, inicio_fila, inicio_columna))
            i += 1
            columna += 1
            continue
        if c == ';':
            tokens.append(Token(PUNTO_Y_COMA, c, inicio_fila, inicio_columna))
            i += 1
            columna += 1
            continue
        if c == ',':
            tokens.append(Token(COMA, c, inicio_fila, inicio_columna))
            i += 1
            columna += 1
            continue

        # Transición a EN_TEXTO
        if c == '"':
            j = i + 1
            #EN_TEXTO: consumir hasta encontrar '"' o salto de línea
            while j < n and texto[j] != '"' and texto[j] != '\n':
                j += 1

            if j < n and texto[j] == '"':
                #Aceptación: hay comilla de cierre
                lexema = texto[i:j + 1]
                tokens.append(Token(TEXTO, lexema, inicio_fila, inicio_columna))
                columna += (j - i + 1)
                i = j + 1
            else:
                # Error: se acabó la línea o el archivo sin cerrar
                lexema = texto[i:j]
                errores.append(ErrorLexico(
                    "Texto sin comilla de cierre",
                    inicio_fila, inicio_columna, lexema
                ))
                columna += (j - i)
                i = j
            continue

        # Transición a EN_NEGATIVO o EN_NUMERO_ENTERO
        if c == '-' or c.isdigit():
            j = i
            es_negativo = False

            # EN_NEGATIVO: si empieza con '-'
            if texto[j] == '-':
                es_negativo = True
                j += 1

            # EN_NUMERO_ENTERO: leer dígitos
            inicio_entero = j
            while j < n and texto[j].isdigit():
                j += 1
            tiene_entero = (j > inicio_entero)

            # Si era negativo y no hay dígitos → error
            if es_negativo and not tiene_entero:
                errores.append(ErrorLexico(
                    "Signo negativo sin dígitos",
                    inicio_fila, inicio_columna, texto[i:j]
                ))
                columna += max(1, j - i)
                i = max(j, i + 1)
                continue

            # EN_NUMERO_DECIMAL: si hay '.'
            if j < n and texto[j] == '.':
                j += 1                    # consumir el punto
                inicio_decimales = j
                while j < n and texto[j].isdigit():
                    j += 1
                if j == inicio_decimales:
                    # Punto sin decimales → error
                    errores.append(ErrorLexico(
                        "Número con punto decimal sin dígitos después",
                        inicio_fila, inicio_columna, texto[i:j]
                    ))
                    columna += (j - i)
                    i = j
                    continue

            # Aceptación: número válido
            lexema = texto[i:j]
            tokens.append(Token(NUMERO, lexema, inicio_fila, inicio_columna))
            columna += (j - i)
            i = j
            continue

        # 
        # Transición a EN_IDENTIFICADOR
        if c.isalpha() or c == '_':
            j = i
            while j < n and (texto[j].isalnum() or texto[j] == '_'):
                j += 1
            lexema = texto[i:j]
            tokens.append(Token(IDENTIFICADOR, lexema, inicio_fila, inicio_columna))
            columna += (j - i)
            i = j
            continue

        # Cualquier otro carácter → ERROR_LEXICO
        errores.append(ErrorLexico(
            f"Carácter no reconocido: {c!r}",
            inicio_fila, inicio_columna, c
        ))
        i += 1
        columna += 1

    # Al final siempre agregamos un token EOF
    tokens.append(Token(EOF, "", fila, columna))

    return tokens, errores