"""
Recorre el documento producido por el parser y:
  1. Valida que 'Operaciones' exista y sea lista.
  2. Para cada operación: valida operandos y evalúa recursivamente.
  3. Detecta errores matemáticos (división entre cero, raíz par de negativo,
     tangente indefinida, etc.).
  4. Construye el árbol de cada operación con resultados en cada nodo.

La evaluación es recursiva porque el anidamiento es recursivo.
"""

import math

from .tokens import OPERACIONES_BINARIAS, OPERACIONES_VALIDAS


# Clases de error
class ErrorEstructuraOperacion:
    """Error de estructura a nivel de operación (falta un campo, tipo incorrecto)."""
    categoria = "ESTRUCTURA"

    def __init__(self, descripcion, fila=0, columna=0, operacion=""):
        self.descripcion = descripcion
        self.fila = fila
        self.columna = columna
        self.operacion = operacion

    def __repr__(self):
        return f"ErrorEstructuraOperacion({self.descripcion!r}, op={self.operacion!r})"


class ErrorMatematico:
    """Error de dominio matemático durante la evaluación."""
    categoria = "MATEMATICO"

    def __init__(self, descripcion, fila=0, columna=0, operacion=""):
        self.descripcion = descripcion
        self.fila = fila
        self.columna = columna
        self.operacion = operacion

    def __repr__(self):
        return f"ErrorMatematico({self.descripcion!r}, op={self.operacion!r})"



# Resultado de cada operación de primer nivel
class ResultadoOperacion:
    def __init__(self, numero, operacion, operandos, resultado, estado):
        self.numero = numero          # número de orden (1, 2, 3, ...)
        self.operacion = operacion    # nombre de la operación
        self.operandos = operandos    # texto legible de los operandos
        self.resultado = resultado    # número o None si hubo error
        self.estado = estado          # "OK" o "ERROR"


# Utilidades de formato
def _formatear_operando(valor, profundidad=0):
    """
    Texto legible para un operando en la tabla de operaciones.
    Ejemplos:
      4.5                              -> "4.5"
      {"Operacion": "POTENCIA", ...}   -> "POTENCIA(10, 3)"
    """
    if profundidad > 2:
        return "..."

    if isinstance(valor, dict) and "Operacion" in valor:
        nombre = valor["Operacion"]
        v1 = _formatear_operando(valor.get("Valor1", "?"), profundidad + 1)
        if "Valor2" in valor:
            v2 = _formatear_operando(valor["Valor2"], profundidad + 1)
            return f"{nombre}({v1}, {v2})"
        return f"{nombre}({v1})"

    if isinstance(valor, float) and valor == int(valor):
        return str(int(valor))

    return str(valor)


# Evaluador
class Evaluador:
    def __init__(self, documento, tokens):
        self.documento = documento
        self.tokens = tokens
        self.resultados = []
        self.errores = []
        self.arboles = []
        self._contador_operacion = 0

    # ---------- utilidades ----------
    def _posicion(self, nombre):
        """
        Busca la posición de un token TEXTO con el nombre de la operación.
        Devuelve (fila, columna) o (0, 0) si no lo encuentra.
        """
        for t in self.tokens:
            if t.tipo == "TEXTO" and t.lexema == f'"{nombre}"':
                return (t.fila, t.columna)
        return (0, 0)

    # ---------- punto de entrada ----------
    def evaluar(self):
        """Devuelve (resultados, errores, arboles)."""
        if not isinstance(self.documento, dict):
            self.errores.append(ErrorEstructuraOperacion(
                "El documento raíz debe ser un objeto"
            ))
            return self.resultados, self.errores, self.arboles

        if "Operaciones" not in self.documento:
            self.errores.append(ErrorEstructuraOperacion(
                "Falta la clave obligatoria 'Operaciones'"
            ))
            return self.resultados, self.errores, self.arboles

        operaciones = self.documento["Operaciones"]
        if not isinstance(operaciones, list):
            self.errores.append(ErrorEstructuraOperacion(
                "'Operaciones' debe ser una lista"
            ))
            return self.resultados, self.errores, self.arboles

        for op in operaciones:
            self._evaluar_operacion_top(op)

        return self.resultados, self.errores, self.arboles

    # ---------- evaluación de nivel superior ----------
    def _evaluar_operacion_top(self, op):
        """Procesa una operación de primer nivel (una entrada de 'Operaciones')."""
        self._contador_operacion += 1
        numero = self._contador_operacion

        if not isinstance(op, dict):
            self.errores.append(ErrorEstructuraOperacion(
                f"La operación #{numero} debe ser un objeto"
            ))
            return

        if "Operacion" not in op or not isinstance(op["Operacion"], str):
            self.errores.append(ErrorEstructuraOperacion(
                f"La operación #{numero} no tiene un campo 'Operacion' válido"
            ))
            return

        nombre = op["Operacion"]
        fila, col = self._posicion(nombre)

        if nombre not in OPERACIONES_VALIDAS:
            self.errores.append(ErrorEstructuraOperacion(
                f"Operación desconocida: {nombre!r}", fila, col, nombre
            ))
            self.resultados.append(ResultadoOperacion(
                numero, nombre, "?", None, "ERROR"
            ))
            return

        # Validar operandos obligatorios
        es_binaria = nombre in OPERACIONES_BINARIAS

        if "Valor1" not in op:
            self.errores.append(ErrorEstructuraOperacion(
                f"La operación {nombre} no tiene 'Valor1'", fila, col, nombre
            ))
            self.resultados.append(ResultadoOperacion(
                numero, nombre, "?", None, "ERROR"
            ))
            return

        if es_binaria and "Valor2" not in op:
            self.errores.append(ErrorEstructuraOperacion(
                f"La operación {nombre} es binaria y no tiene 'Valor2'",
                fila, col, nombre
            ))
            self.resultados.append(ResultadoOperacion(
                numero, nombre, "?", None, "ERROR"
            ))
            return

        # Texto legible de los operandos para la tabla
        if es_binaria:
            operandos_texto = (
                f'{_formatear_operando(op["Valor1"])}, '
                f'{_formatear_operando(op["Valor2"])}'
            )
        else:
            operandos_texto = _formatear_operando(op["Valor1"])

        # Evaluación recursiva
        resultado_valor, arbol = self._evaluar_dict(op)

        if resultado_valor is None:
            self.resultados.append(ResultadoOperacion(
                numero, nombre, operandos_texto, None, "ERROR"
            ))
            return

        self.resultados.append(ResultadoOperacion(
            numero, nombre, operandos_texto, resultado_valor, "OK"
        ))
        self.arboles.append(arbol)

    # ---------- evaluación recursiva ----------
    def _evaluar_dict(self, op):
        """
        Evalúa un objeto-operación (puede ser de primer nivel o anidado).
        Devuelve (resultado, arbol) o (None, None) si algo falla.
        """
        nombre = op["Operacion"]
        es_binaria = nombre in OPERACIONES_BINARIAS

        # Evaluar operandos primero (recursión)
        r1, a1 = self._evaluar_valor(op["Valor1"])
        if r1 is None:
            return None, None

        if es_binaria:
            r2, a2 = self._evaluar_valor(op["Valor2"])
            if r2 is None:
                return None, None
        else:
            r2 = None

        # Aplicar la operación (puede lanzar ErrorMatematico)
        try:
            resultado = self._aplicar_operacion(nombre, r1, r2)
        except ErrorMatematico as e:
            self.errores.append(e)
            return None, None

        # Construir el nodo del árbol
        if es_binaria:
            arbol = {
                "tipo": "operacion",
                "nombre": nombre,
                "resultado": resultado,
                "hijos": [a1, a2],
            }
        else:
            arbol = {
                "tipo": "operacion",
                "nombre": nombre,
                "resultado": resultado,
                "hijos": [a1],
            }

        return resultado, arbol

    def _evaluar_valor(self, valor):
        """Evalúa un valor: número o dict-operación."""
        # bool es subclase de int; no lo aceptamos como número
        if isinstance(valor, bool):
            self.errores.append(ErrorEstructuraOperacion(
                "Se esperaba un número o una operación anidada"
            ))
            return None, None

        if isinstance(valor, (int, float)):
            return valor, {
                "tipo": "numero",
                "valor": valor,
                "hijos": [],
            }

        if isinstance(valor, dict):
            if "Operacion" not in valor:
                self.errores.append(ErrorEstructuraOperacion(
                    "El objeto anidado no tiene 'Operacion'"
                ))
                return None, None
            return self._evaluar_dict(valor)

        self.errores.append(ErrorEstructuraOperacion(
            f"Se esperaba un número o una operación anidada, se recibió: {valor!r}"
        ))
        return None, None

    # ---------- reglas matemáticas ----------
    def _aplicar_operacion(self, nombre, v1, v2):
        """
        Aplica la operación. Lanza ErrorMatematico si el dominio no es válido.
        """
        fila, col = self._posicion(nombre)

        # ---------- binarias ----------
        if nombre == "SUMA":
            return v1 + v2

        if nombre == "RESTA":
            return v1 - v2

        if nombre == "MULTIPLICACION":
            return v1 * v2

        if nombre == "DIVISION":
            if v2 == 0:
                raise ErrorMatematico(
                    "División entre cero", fila, col, nombre
                )
            return v1 / v2

        if nombre == "POTENCIA":
            resultado = v1 ** v2
            if isinstance(resultado, complex):
                raise ErrorMatematico(
                    "POTENCIA produce un número complejo", fila, col, nombre
                )
            return resultado

        if nombre == "RAIZ":
            # Requiere índice entero positivo
            if not isinstance(v2, int) or v2 <= 0:
                raise ErrorMatematico(
                    "RAIZ requiere un índice entero positivo",
                    fila, col, nombre
                )
            # Raíz par de negativo → no real
            if v2 % 2 == 0 and v1 < 0:
                raise ErrorMatematico(
                    "Raíz de índice par de un número negativo no es real",
                    fila, col, nombre
                )
            # Raíz impar de negativo → real negativo
            if v1 < 0 and v2 % 2 == 1:
                return -((-v1) ** (1 / v2))
            return v1 ** (1 / v2)

        if nombre == "MOD":
            if v2 == 0:
                raise ErrorMatematico(
                    "MOD con divisor cero", fila, col, nombre
                )
            return v1 % v2

        # ---------- unarias ----------
        if nombre == "INVERSO":
            if v1 == 0:
                raise ErrorMatematico(
                    "INVERSO de cero", fila, col, nombre
                )
            return 1 / v1

        if nombre == "SENO":
            return math.sin(math.radians(v1))

        if nombre == "COSENO":
            return math.cos(math.radians(v1))

        if nombre == "TANGENTE":
            # Indefinida en 90 + 180k. Usamos módulo 180 para cubrir todos.
            if abs((v1 % 180) - 90) < 1e-9:
                raise ErrorMatematico(
                    "TANGENTE indefinida en ángulo 90 + 180k",
                    fila, col, nombre
                )
            return math.tan(math.radians(v1))

        raise ErrorMatematico(
            f"Operación no implementada: {nombre}", fila, col, nombre
        )