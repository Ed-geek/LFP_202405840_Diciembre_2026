"""
Construcción y renderizado de árboles de operaciones con Graphviz.

Cada árbol es un dict:
  {"tipo": "operacion", "nombre": "SUMA", "resultado": 9.82, "hijos": [...]}
  {"tipo": "numero", "valor": 4.5, "hijos": []}
"""

import subprocess
from pathlib import Path


# Traducción de nombres en español (LSON) a nombres de Graphviz.
COLORES_DOT = {
    "amarillo": "yellow",
    "rojo": "red",
    "verde": "green",
    "azul": "blue",
    "negro": "black",
    "blanco": "white",
    "gris": "gray",
    "naranja": "orange",
    "morado": "purple",
    "rosa": "pink",
    "cafe": "brown",
}

FORMAS_DOT = {
    "circulo": "ellipse",
    "elipse": "ellipse",
    "rectangulo": "box",
    "cuadrado": "box",
    "diamante": "diamond",
    "rombo": "diamond",
}


def _mapear_color(nombre, default="yellow"):
    if not nombre:
        return default
    return COLORES_DOT.get(str(nombre).lower().strip(), default)


def _mapear_forma(nombre, default="ellipse"):
    if not nombre:
        return default
    return FORMAS_DOT.get(str(nombre).lower().strip(), default)


def _formatear_resultado(v):
    """Evita mostrar 9.820000000000001 o 1000.0."""
    if isinstance(v, float):
        if v == int(v):
            return str(int(v))
        return f"{v:.6g}"
    return str(v)


def construir_dot(arboles, titulo="", color_fondo="Amarillo",
                  color_fuente="Rojo", forma="Circulo"):
    """
    Devuelve el código DOT que dibuja todos los árboles en una sola imagen.
    """
    fillcolor = _mapear_color(color_fondo, "yellow")
    fontcolor = _mapear_color(color_fuente, "red")
    shape = _mapear_forma(forma, "ellipse")

    lineas = []
    lineas.append("digraph G {")
    lineas.append("    rankdir=TB;")
    lineas.append("    splines=true;")
    lineas.append("    nodesep=0.4;")
    lineas.append("    ranksep=0.5;")

    if titulo:
        titulo_escapado = str(titulo).replace('"', '\\"')
        lineas.append(f'    label="{titulo_escapado}";')
        lineas.append('    labelloc=t;')
        lineas.append('    fontsize=20;')

    lineas.append(
        f'    node [shape={shape}, style=filled, '
        f'fillcolor="{fillcolor}", fontcolor="{fontcolor}", fontsize=16];'
    )

    contador = [0]

    def agregar_nodo(arbol):
        mi_id = f"n{contador[0]}"
        contador[0] += 1

        if arbol["tipo"] == "operacion":
            etiqueta = (
                f'{arbol["nombre"]}\\n'
                f'{_formatear_resultado(arbol["resultado"])}'
            )
        else:
            etiqueta = _formatear_resultado(arbol["valor"])

        lineas.append(f'    {mi_id} [label="{etiqueta}"];')

        for hijo in arbol["hijos"]:
            hijo_id = agregar_nodo(hijo)
            lineas.append(f'    {mi_id} -> {hijo_id};')

        return mi_id

    for arbol in arboles:
        agregar_nodo(arbol)

    lineas.append("}")
    return "\n".join(lineas)


def renderizar(dot_code, ruta_salida, formato="png"):
    """
    Ejecuta 'dot' de Graphviz para generar la imagen.
    Devuelve (ok, mensaje_error).
    """
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    try:
        subprocess.run(
            ["dot", f"-T{formato}", "-o", str(ruta)],
            input=dot_code,
            text=True,
            capture_output=True,
            check=True,
        )
        return True, None
    except FileNotFoundError:
        return False, "Graphviz no está instalado (comando 'dot' no encontrado)"
    except subprocess.CalledProcessError as e:
        return False, f"dot falló: {e.stderr}"