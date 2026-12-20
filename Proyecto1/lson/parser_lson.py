"""
Parser (analizador sintáctico)

Toma la lista de tokens producida por automata.py y construye un
diccionario de Python que representa el documento.

El parser NO valida operandos ni nombres de operación.
Eso lo hace el evaluador (lson/evaluador.py).
"""

from .tokens import (
    LLAVE_ABRE, LLAVE_CIERRA,
    CORCHETE_ABRE, CORCHETE_CIERRA,
    DOS_PUNTOS, PUNTO_Y_COMA, COMA,
    TEXTO, NUMERO, IDENTIFICADOR, EOF,
)


class ErrorEstructura:
    """Error detectado por el parser (sintaxis de LSON)."""

    categoria = "ESTRUCTURA"

    def __init__(self, descripcion, fila, columna, lexema=""):
        self.descripcion = descripcion
        self.fila = fila
        self.columna = columna
        self.lexema = lexema

    def __repr__(self):
        return (f"ErrorEstructura({self.descripcion!r}, "
                f"fila={self.fila}, col={self.columna})")


class ParserLSON:
    """
    Parser descendente recursivo para LSON.
    """

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errores = []

    # ---------- utilidades de recorrido ----------
    def _actual(self):
        """Devuelve el token actual, o EOF si nos pasamos."""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # siempre hay EOF al final

    def _avanzar(self):
        """Consume el token actual."""
        if self.pos < len(self.tokens):
            self.pos += 1

    def _error(self, descripcion, token=None):
        """Registra un error de estructura con la posición del token."""
        if token is None:
            token = self._actual()
        self.errores.append(ErrorEstructura(
            descripcion, token.fila, token.columna, token.lexema
        ))

    # ---------- punto de entrada ----------
    def parsear(self):
        """
        Analiza todo el documento.
        Devuelve el diccionario raíz o None si hubo error fatal.
        """
        # Regla: Documento ::= Objeto
        if self._actual().tipo != LLAVE_ABRE:
            self._error("Se esperaba '{' al inicio del documento")
            return None

        self._avanzar()
        objeto = self._parsear_objeto_contenido()

        if self._actual().tipo != LLAVE_CIERRA:
            self._error("Se esperaba '}' para cerrar el objeto raíz")
            return None
        self._avanzar()

        # Ya cerramos el objeto raíz. No debe quedar nada más.
        if self._actual().tipo != EOF:
            self._error("Hay contenido después del cierre del objeto raíz")

        return objeto

    # ---------- objetos ----------
    def _parsear_objeto_contenido(self):
        """
        Se llama DESPUÉS de consumir '{'.
        Devuelve un diccionario {clave: valor}.
        """
        pares = {}

        while self._actual().tipo not in (LLAVE_CIERRA, EOF):
            par = self._parsear_par()
            if par is None:
                break

            clave, valor = par

            if clave in pares:
                self._error(f"Clave duplicada: {clave!r}")

            pares[clave] = valor

            # Después de un par se espera ';' o '}'.
            tipo = self._actual().tipo
            if tipo == PUNTO_Y_COMA:
                self._avanzar()
            elif tipo == LLAVE_CIERRA:
                break
            elif tipo == COMA:
                self._error("Se usó ',' como separador; en LSON se usa ';'")
                self._avanzar()
            else:
                self._error("Se esperaba ';' o '}' después del par")
                break

        return pares

    def _parsear_par(self):
        """
        Par ::= TEXTO ':' Valor
        Devuelve (clave_sin_comillas, valor).
        """
        if self._actual().tipo != TEXTO:
            self._error("Se esperaba una clave entre comillas dobles")
            return None

        token_clave = self._actual()
        # Quitamos las comillas: '"Operacion"' -> 'Operacion'
        clave = token_clave.lexema[1:-1]
        self._avanzar()

        if self._actual().tipo != DOS_PUNTOS:
            self._error("Se esperaba ':' después de la clave")
            return None
        self._avanzar()

        valor = self._parsear_valor()
        if valor is None:
            return None

        return (clave, valor)

    # ---------- valores ----------
    def _parsear_valor(self):
        """
        Valor ::= TEXTO | NUMERO | Objeto | Lista
        """
        t = self._actual()

        if t.tipo == TEXTO:
            self._avanzar()
            return t.lexema[1:-1]   # sin comillas

        if t.tipo == NUMERO:
            self._avanzar()
            # Convertimos a int o float según corresponda.
            if '.' in t.lexema:
                return float(t.lexema)
            return int(t.lexema)

        if t.tipo == LLAVE_ABRE:
            self._avanzar()
            obj = self._parsear_objeto_contenido()
            if self._actual().tipo != LLAVE_CIERRA:
                self._error("Se esperaba '}' para cerrar el objeto anidado")
                return None
            self._avanzar()
            return obj

        if t.tipo == CORCHETE_ABRE:
            self._avanzar()
            lista = self._parsear_lista_contenido()
            if self._actual().tipo != CORCHETE_CIERRA:
                self._error("Se esperaba ']' para cerrar la lista")
                return None
            self._avanzar()
            return lista

        self._error("Se esperaba un valor (texto, número, objeto o lista)")
        return None

    # ---------- listas ----------
    def _parsear_lista_contenido(self):
        """
        Se llama DESPUÉS de consumir '['.
        Devuelve una lista de valores.
        """
        items = []

        while self._actual().tipo not in (CORCHETE_CIERRA, EOF):
            valor = self._parsear_valor()
            if valor is None:
                break
            items.append(valor)

            tipo = self._actual().tipo
            if tipo == PUNTO_Y_COMA:
                self._avanzar()
            elif tipo == CORCHETE_CIERRA:
                break
            elif tipo == COMA:
                self._error("Se usó ',' como separador; en LSON se usa ';'")
                self._avanzar()
            else:
                self._error("Se esperaba ';' o ']' después del elemento")
                break

        return items


def parsear_lson(tokens):
    """
    Función de conveniencia: crea el parser, lo ejecuta y devuelve
    (documento, errores).
    """
    parser = ParserLSON(tokens)
    documento = parser.parsear()
    return documento, parser.errores