# No contiene lógica del AFD; solo constantes y una estructura de datos.

# ---------- Tipos de token ----------

LLAVE_ABRE = "LLAVE_ABRE"
LLAVE_CIERRA = "LLAVE_CIERRA"
CORCHETE_ABRE = "CORCHETE_ABRE"
CORCHETE_CIERRA = "CORCHETE_CIERRA"
DOS_PUNTOS = "DOS_PUNTOS"
PUNTO_Y_COMA = "PUNTO_Y_COMA"
COMA = "COMA"

TEXTO = "TEXTO"
NUMERO = "NUMERO"
IDENTIFICADOR = "IDENTIFICADOR"

EOF = "EOF"
DESCONOCIDO = "DESCONOCIDO"


# ---------- Clase Token ----------
class Token:
    """
    Representa un lexema reconocido por el AFD.
    Guarda: tipo, lexema, fila y columna donde EMPIEZA el token.
    """

    def __init__(self, tipo, lexema, fila, columna):
        self.tipo = tipo
        self.lexema = lexema
        self.fila = fila
        self.columna = columna

    def __repr__(self):
        # Útil cuando imprimimos la lista de tokens para depurar.
        return (f"Token(tipo={self.tipo}, lexema={self.lexema!r}, "
                f"fila={self.fila}, columna={self.columna})")


# ---------- Conjuntos de validación ----------
# Estos conjuntos los usará el parser/validador, no el AFD.

# Operaciones binarias: reciben exactamente Valor1 y Valor2.
OPERACIONES_BINARIAS = {
    "SUMA",
    "RESTA",
    "MULTIPLICACION",
    "DIVISION",
    "POTENCIA",
    "RAIZ",
    "MOD",
}

# Operaciones unarias: reciben exactamente Valor1.
OPERACIONES_UNARIAS = {
    "INVERSO",
    "SENO",
    "COSENO",
    "TANGENTE",
}

# Todas las operaciones válidas (unión de las dos anteriores).
OPERACIONES_VALIDAS = OPERACIONES_BINARIAS | OPERACIONES_UNARIAS

# Claves válidas que pueden aparecer en un objeto LSON.
CLAVES_VALIDAS = {
    "Operaciones",
    "Operacion",
    "Valor1",
    "Valor2",
    "Texto",
    "Color-Fondo-Nodo",
    "Color-Fuente-Nodo",
    "Forma-Nodo",
}