# src/models.py
class Organizacion:
    def __init__(self, id, nombre, fila, columna):
        self.id = id
        self.nombre = nombre
        self.fila = fila
        self.columna = columna


class Agente:
    def __init__(self, id, nombre, rol, objetivo, organizacion_id, fila, columna):
        self.id = id
        self.nombre = nombre
        self.rol = rol
        self.objetivo = objetivo
        self.organizacion_id = organizacion_id   # guardamos el id, NO el objeto
        self.fila = fila
        self.columna = columna


class Relacion:
    def __init__(self, tipo, origen, destino, fila, columna):
        # tipo: 'SUPERVISA' o 'COMUNICA'
        self.tipo = tipo
        self.origen = origen
        self.destino = destino
        self.fila = fila
        self.columna = columna


class Tarea:
    def __init__(self, id, descripcion, asignada_a, fila, columna):
        self.id = id
        self.descripcion = descripcion
        self.asignada_a = asignada_a   # id del agente responsable
        self.fila = fila
        self.columna = columna


class Modelo:
    """El 'resultado' del parseo: un montón de objetos ya validados
    sintácticamente. Es lo que el validator va a revisar después."""
    def __init__(self):
        self.organizaciones = []
        self.agentes = []
        self.relaciones = []
        self.tareas = []