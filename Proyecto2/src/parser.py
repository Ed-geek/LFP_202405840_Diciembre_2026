from .models import Organizacion, Agente, Relacion, Tarea, Modelo


class ErrorSintactico:
    def __init__(self, descripcion, lexema, fila, columna):
        self.categoria = "sintactico"
        self.descripcion = descripcion
        self.lexema = lexema
        self.fila = fila
        self.columna = columna

    def __repr__(self):
        return (f"ErrorSintactico(desc={self.descripcion!r}, "
                f"lexema={self.lexema!r}, fila={self.fila}, col={self.columna})")


# Orden en el que deben aparecer las secciones del archivo
ORDEN_SECCIONES = {
    "ORGANIZACION": 0,
    "AGENTE": 1,
    "SUPERVISA": 2,
    "COMUNICA": 2,
    "TAREA": 3,
}


class Parser:
    """
    Analizador sintáctico descendente recursivo (GLC).

    Uso:
        parser = Parser(tokens)
        modelo, errores = parser.analizar()
    """

    def __init__(self, tokens):
        self.tokens = tokens          # lista de Token (ya viene con EOF al final)
        self.pos = 0                  # índice del token actual
        self.errores = []             # lista de ErrorSintactico
        self.modelo = Modelo()

    # UTILIDADES (mini-ayudantes para leer tokens)
    def _tok(self):
        """Token actual. Si nos pasamos, devolvemos el último (EOF)"""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]

    def _avanzar(self):
        """Consume el token actual y devuelve el siguiente"""
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return self.tokens[self.pos]

    def _es(self, tipo):
        """¿El token actual es de este tipo?"""
        return self._tok().tipo == tipo

    def _esperar(self, tipo, contexto=""):
        """Si el token actual es `tipo`, lo consume y lo devuelve.
        Si no, registra error y NO consume (para no perder el contexto)"""
        t = self._tok()
        if t.tipo == tipo:
            self._avanzar()
            return t
        msg = f"Se esperaba {tipo}"
        if contexto:
            msg += f" ({contexto})"
        msg += f", se encontró {t.tipo}"
        self._error(msg)
        return None

    def _error(self, mensaje):
        """Registra un error en la posición del token actual"""
        t = self._tok()
        self.errores.append(ErrorSintactico(mensaje, t.lexema, t.fila, t.columna))

    def _recuperar_campo(self):
        """Estrategia de recuperación: saltar hasta `;` (consumirla) o
        hasta `}` (NO consumir, para que el bloque lo cierre)."""
        while not self._es("SEMICOLON") and not self._es("RBRACE") and not self._es("EOF"):
            self._avanzar()
        if self._es("SEMICOLON"):
            self._avanzar()

    # CAMPO GENÉRICO:  IDENT COLON <tipo_valor> SEMICOLON
    def _campo(self, nombre_esperado, tipo_valor):
        """
        Parsea un campo con forma `nombre_esperado: <valor>;`.
        Verifica que:
          1) el IDENT sea el nombre del campo
          2) después venga `:`
          3) el valor sea del tipo correcto
          4) termine en `;`
        Devuelve el Token del valor o None si hubo error.
        """
        # 1) nombre del campo
        t = self._tok()
        if t.tipo != "IDENT":
            self._error(f"Se esperaba el campo '{nombre_esperado}'")
            self._recuperar_campo()
            return None
        if t.lexema != nombre_esperado:
            self._error(f"Se esperaba el campo '{nombre_esperado}', se encontró '{t.lexema}'")
            self._recuperar_campo()
            return None
        self._avanzar()  # consume IDENT

        # 2) ':'
        if not self._es("COLON"):
            self._error(f"Se esperaba ':' después de '{nombre_esperado}'")
            self._recuperar_campo()
            return None
        self._avanzar()  # consume COLON

        # 3) valor del tipo correcto
        if not self._es(tipo_valor):
            self._error(f"Se esperaba {tipo_valor} como valor de '{nombre_esperado}', "
                        f"se encontró {self._tok().tipo}")
            self._recuperar_campo()
            return None
        valor = self._avanzar()  # consume valor

        # 4) ';'
        if not self._es("SEMICOLON"):
            self._error(f"Se esperaba ';' después del valor de '{nombre_esperado}'")
            self._recuperar_campo()
            return None
        self._avanzar()  # consume SEMICOLON
        return valor

    # PUNTO DE ENTRADA
    def analizar(self):
        self._programa()
        return self.modelo, self.errores

    # REGLA: programa → organizaciones agentes relaciones tareas EOF
    def _programa(self):
        """
        Recorre los tokens de arriba abajo. Cada token top-level debe ser
        el inicio de un bloque o relación. Registramos errores de orden
        pero seguimos parseando (para reunir más errores en una pasada)
        """
        ultima_fase = -1
        vimos_organizacion = False
        vimos_agente = False

        while not self._es("EOF"):
            t = self._tok()
            if t.tipo not in ORDEN_SECCIONES:
                self._error(f"Token inesperado: '{t.tipo}'")
                self._avanzar()
                continue

            fase = ORDEN_SECCIONES[t.tipo]
            if fase < ultima_fase:
                self._error(f"'{t.tipo}' fuera de orden (aparece después de una sección posterior)")
            else:
                ultima_fase = fase

            if t.tipo == "ORGANIZACION":
                vimos_organizacion = True
                self._organizacion()
            elif t.tipo == "AGENTE":
                vimos_agente = True
                self._agente()
            elif t.tipo in ("SUPERVISA", "COMUNICA"):
                self._relacion()
            elif t.tipo == "TAREA":
                self._tarea()

        if not vimos_organizacion:
            self._error("Debe haber al menos una ORGANIZACION")
        if not vimos_agente:
            self._error("Debe haber al menos un AGENTE")

    # REGLA: organizacion → ORGANIZACION IDENT { nombre } 
    def _organizacion(self):
        kw = self._avanzar()  # ORGANIZACION
        id_tok = self._esperar("IDENT", "identificador de la organización")
        self._esperar("LBRACE", "inicio del bloque organización")
        nombre = self._campo("nombre", "STRING")
        self._esperar("RBRACE", "cierre del bloque organización")

        if id_tok and nombre:
            self.modelo.organizaciones.append(
                Organizacion(id_tok.lexema, nombre.lexema, kw.fila, kw.columna)
            )

    # REGLA: agente → AGENTE IDENT { nombre rol objetivo organizacion }
    def _agente(self):
        kw = self._avanzar()  # AGENTE
        id_tok = self._esperar("IDENT", "identificador del agente")
        self._esperar("LBRACE", "inicio del bloque agente")
        nombre = self._campo("nombre", "STRING")
        rol = self._campo("rol", "STRING")
        objetivo = self._campo("objetivo", "STRING")
        org = self._campo("organizacion", "IDENT")
        self._esperar("RBRACE", "cierre del bloque agente")

        if id_tok and nombre and rol and objetivo and org:
            self.modelo.agentes.append(
                Agente(id_tok.lexema, nombre.lexema, rol.lexema,
                       objetivo.lexema, org.lexema, kw.fila, kw.columna)
            )

    # REGLA: relacion → SUPERVISA|COMUNICA IDENT -> IDENT ;
    def _relacion(self):
        kw = self._avanzar()  # SUPERVISA o COMUNICA
        origen = self._esperar("IDENT", "origen de la relación")
        self._esperar("ARROW", "flecha '->'")
        destino = self._esperar("IDENT", "destino de la relación")
        self._esperar("SEMICOLON", "fin de la relación")

        if origen and destino:
            self.modelo.relaciones.append(
                Relacion(kw.tipo, origen.lexema, destino.lexema, kw.fila, kw.columna)
            )

    # REGLA: tarea → TAREA IDENT { descripción asignada_a }
    def _tarea(self):
        kw = self._avanzar()  # TAREA
        id_tok = self._esperar("IDENT", "identificador de la tarea")
        self._esperar("LBRACE", "inicio del bloque tarea")
        descripcion = self._campo("descripción", "STRING")
        asignada_a = self._campo("asignada_a", "IDENT")
        self._esperar("RBRACE", "cierre del bloque tarea")

        if id_tok and descripcion and asignada_a:
            self.modelo.tareas.append(
                Tarea(id_tok.lexema, descripcion.lexema,
                      asignada_a.lexema, kw.fila, kw.columna)
            )