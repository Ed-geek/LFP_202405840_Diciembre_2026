#AFD
from .token import Token, ErrorLexico

# Palabras reservadas del lenguaje. Cualquier identificador que coincida
# con una de estas se emite como su propio tipo (no como IDENT).
RESERVADAS = {"ORGANIZACION", "AGENTE", "SUPERVISA", "COMUNICA", "TAREA"}


class Lexer:
    """
    Uso:
        lexer = Lexer(texto)
        tokens, errores = lexer.analizar()
    """

    def __init__(self, texto: str):
        self.texto = texto
        self.pos = 0        # índice absoluto en el texto
        self.fila = 1       # fila actual (1-based)
        self.columna = 1    # columna actual (1-based)
        self.tokens: list[Token] = []
        self.errores: list[ErrorLexico] = []

    # ---------- utilidades de lectura ----------
    def _actual(self):
        """Devuelve el carácter en la posición actual o None si llegamos al final."""
        if self.pos >= len(self.texto):
            return None
        return self.texto[self.pos]

    def _avanzar(self):
        """Consume un carácter y actualiza fila/columna."""
        c = self.texto[self.pos]
        self.pos += 1
        if c == "\n":
            self.fila += 1
            self.columna = 1
        else:
            self.columna += 1
        return c

    # ---------- AFD principal ----------
    def analizar(self):
        """
        Recorre todo el texto. Cada 'iteración' del while es un estado del AFD.
        Al terminar, agrega un token EOF para que el parser sepa dónde parar.
        """
        while self.pos < len(self.texto):
            c = self._actual()

            # ---- q0: ignorar espacios, tabs, retornos ----
            if c in " \t\r\n":
                self._avanzar()
                continue

            # Guardamos la posición de INICIO del posible token
            fila_ini = self.fila
            col_ini = self.columna

            # ---- q0 -> transiciones de un solo carácter ----
            if c == "{":
                self._avanzar()
                self.tokens.append(Token("LBRACE", "{", fila_ini, col_ini))
                continue

            if c == "}":
                self._avanzar()
                self.tokens.append(Token("RBRACE", "}", fila_ini, col_ini))
                continue

            if c == ":":
                self._avanzar()
                self.tokens.append(Token("COLON", ":", fila_ini, col_ini))
                continue

            if c == ";":
                self._avanzar()
                self.tokens.append(Token("SEMICOLON", ";", fila_ini, col_ini))
                continue

            # ---- q0 --'-'--> qDASH: esperamos '>' para emitir ARROW ----
            if c == "-":
                self._avanzar()
                if self._actual() == ">":
                    self._avanzar()
                    self.tokens.append(Token("ARROW", "->", fila_ini, col_ini))
                else:
                    self.errores.append(ErrorLexico(
                        "Se esperaba '>' después de '-'",
                        "-", fila_ini, col_ini))
                continue

            # ---- q0 --'"'--> qSTR: leer hasta la comilla de cierre ----
            if c == '"':
                self._avanzar()  # consumimos la comilla inicial
                valor = ""
                cerrada = False
                while self.pos < len(self.texto):
                    cc = self._actual()
                    # Regla: NO se permiten saltos de línea dentro de cadena
                    if cc == "\n":
                        break
                    if cc == '"':
                        self._avanzar()
                        cerrada = True
                        break
                    valor += cc
                    self._avanzar()
                if cerrada:
                    self.tokens.append(Token("STRING", valor, fila_ini, col_ini))
                else:
                    self.errores.append(ErrorLexico(
                        "Cadena sin cerrar (falta '\"')",
                        valor, fila_ini, col_ini))
                continue

            # ---- q0 --letra/_--> qID: leer identificador o palabra reservada ----
            # Usamos isalpha() para admitir letras acentuadas (p.ej. 'descripción')
            if c.isalpha() or c == "_":
                lex = ""
                while self.pos < len(self.texto):
                    cc = self._actual()
                    if cc.isalnum() or cc == "_":
                        lex += cc
                        self._avanzar()
                    else:
                        break
                if lex in RESERVADAS:
                    self.tokens.append(Token(lex, lex, fila_ini, col_ini))
                else:
                    self.tokens.append(Token("IDENT", lex, fila_ini, col_ini))
                continue

            # ---- qERR: carácter no reconocido, pero seguimos ----
            self._avanzar()
            self.errores.append(ErrorLexico(
                f"Carácter inválido: '{c}'",
                c, fila_ini, col_ini))

        # Token especial de fin de archivo
        self.tokens.append(Token("EOF", "", self.fila, self.columna))
        return self.tokens, self.errores