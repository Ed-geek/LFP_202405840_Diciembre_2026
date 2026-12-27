# src/validator.py
class ErrorConsistencia:
    def __init__(self, descripcion, lexema, fila, columna):
        self.categoria = "consistencia"
        self.descripcion = descripcion
        self.lexema = lexema
        self.fila = fila
        self.columna = columna

    def __repr__(self):
        return (f"ErrorConsistencia(desc={self.descripcion!r}, "
                f"lexema={self.lexema!r}, fila={self.fila}, col={self.columna})")


class Validator:
    """
    Revisa las reglas de consistencia del modelo ya parseado.
    """

    def __init__(self, modelo):
        self.modelo = modelo
        self.errores = []

    def _error(self, mensaje, obj):
        """Registra un error usando fila/columna del objeto infractor."""
        self.errores.append(ErrorConsistencia(mensaje, obj.id if hasattr(obj, 'id') else '', obj.fila, obj.columna))

    def validar(self):
        self._validar_ids_organizaciones()
        self._validar_ids_agentes()
        self._validar_ids_tareas()
        self._validar_referencias_organizacion()
        self._validar_referencias_tareas()
        self._validar_relaciones()
        self._validar_supervision_unica()
        self._validar_ciclos_supervision()
        return self.errores

    # 1) IDs únicos por tipo de entidad
    def _validar_ids_organizaciones(self):
        vistos = {}
        for o in self.modelo.organizaciones:
            if o.id in vistos:
                self._error(
                    f"Organización duplicada: '{o.id}' "
                    f"(ya declarada en fila {vistos[o.id].fila})", o)
            else:
                vistos[o.id] = o

    def _validar_ids_agentes(self):
        vistos = {}
        for a in self.modelo.agentes:
            if a.id in vistos:
                self._error(
                    f"Agente duplicado: '{a.id}' "
                    f"(ya declarado en fila {vistos[a.id].fila})", a)
            else:
                vistos[a.id] = a

    def _validar_ids_tareas(self):
        vistos = {}
        for t in self.modelo.tareas:
            if t.id in vistos:
                self._error(
                    f"Tarea duplicada: '{t.id}' "
                    f"(ya declarada en fila {vistos[t.id].fila})", t)
            else:
                vistos[t.id] = t

    # 2) Referencias: AGENTE.organizacion debe existir
    def _validar_referencias_organizacion(self):
        ids_orgs = {o.id for o in self.modelo.organizaciones}
        for a in self.modelo.agentes:
            if a.organizacion_id not in ids_orgs:
                self._error(
                    f"El agente '{a.id}' referencia la organización inexistente "
                    f"'{a.organizacion_id}'", a)

    # 3) Referencias: TAREA.asignada_a debe existir
    def _validar_referencias_tareas(self):
        ids_agentes = {a.id for a in self.modelo.agentes}
        for t in self.modelo.tareas:
            if t.asignada_a not in ids_agentes:
                self._error(
                    f"La tarea '{t.id}' está asignada al agente inexistente "
                    f"'{t.asignada_a}'", t)

    # 4) Relaciones: origen y destino existen, no hay auto-relación
    def _validar_relaciones(self):
        ids_agentes = {a.id for a in self.modelo.agentes}
        for r in self.modelo.relaciones:
            if r.origen not in ids_agentes:
                self._error(
                    f"Relación {r.tipo}: origen '{r.origen}' no existe", r)
            if r.destino not in ids_agentes:
                self._error(
                    f"Relación {r.tipo}: destino '{r.destino}' no existe", r)
            if r.origen == r.destino:
                self._error(
                    f"Relación {r.tipo}: un agente no puede relacionarse consigo "
                    f"mismo ('{r.origen}')", r)

    # 5) Cada agente tiene como máximo UN supervisor directo
    def _validar_supervision_unica(self):
        
        """Recorremos las relaciones SUPERVISA y contamos cuántas veces
        aparece cada agente como DESTINO (supervisado). Si >1 → error."""

        supervisores_por_agente = {}
        for r in self.modelo.relaciones:
            if r.tipo != "SUPERVISA":
                continue
            if r.destino in supervisores_por_agente:
                self._error(
                    f"El agente '{r.destino}' tiene más de un supervisor "
                    f"(ya tenía a '{supervisores_por_agente[r.destino]}')", r)
            else:
                supervisores_por_agente[r.destino] = r.origen

    # 6) Sin ciclos en el grafo de supervisión
    def _validar_ciclos_supervision(self):
        """
        Construimos un grafo dirigido con las relaciones SUPERVISA y
        buscamos ciclos usando DFS (búsqueda en profundidad) con 3 estados
        por nodo:
          0 = no visitado
          1 = en la pila de recursión (si lo volvemos a ver, hay ciclo)
          2 = ya terminado
        """
        # lista de adyacencia: supervisor -> [supervisados]
        grafo = {}
        for r in self.modelo.relaciones:
            if r.tipo == "SUPERVISA":
                grafo.setdefault(r.origen, []).append(r.destino)

        estado = {}   # agente_id -> 0/1/2

        def dfs(nodo, camino):
            estado[nodo] = 1
            for vecino in grafo.get(nodo, []):
                if estado.get(vecino, 0) == 0:
                    dfs(vecino, camino + [vecino])
                elif estado.get(vecino, 0) == 1:
                    # ¡Ciclo! Reportamos usando la relación original
                    ciclo = " -> ".join(camino + [vecino])
                    # Buscamos la relación que cierra el ciclo para
                    # tener fila/columna
                    for r in self.modelo.relaciones:
                        if (r.tipo == "SUPERVISA"
                                and r.origen == camino[-1]
                                and r.destino == vecino):
                            self._error(
                                f"Ciclo de supervisión detectado: {ciclo}", r)
                            break
            estado[nodo] = 2

        for a in self.modelo.agentes:
            if estado.get(a.id, 0) == 0:
                dfs(a.id, [a.id])