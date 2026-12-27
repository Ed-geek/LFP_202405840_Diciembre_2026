class Token:
    
    # Representa un pedazo con significado del archivo .agent.
   
    def __init__(self, tipo: str, lexema: str, fila: int, columna: int):
        self.tipo = tipo
        self.lexema = lexema
        self.fila = fila
        self.columna = columna

    def __repr__(self) -> str:
        return f"Token(tipo={self.tipo!r}, lexema={self.lexema!r}, fila={self.fila}, col={self.columna})"


class ErrorLexico:
    #Error detectado por el AFD. Guardamos también la categoría ('lexico')

    def __init__(self, descripcion: str, lexema: str, fila: int, columna: int):
        self.categoria = "lexico"
        self.descripcion = descripcion
        self.lexema = lexema
        self.fila = fila
        self.columna = columna

    def __repr__(self) -> str:
        return (f"ErrorLexico(desc={self.descripcion!r}, "
                f"lexema={self.lexema!r}, fila={self.fila}, col={self.columna})")