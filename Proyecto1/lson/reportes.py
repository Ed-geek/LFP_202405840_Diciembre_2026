"""
Generación de reportes HTML y JSON de errores.

- RESULTADOS_<CARNET>.html: tablas de lexemas, errores y operaciones.
- ERRORES_<CARNET>.json:    errores en JSON válido.

Nota: aquí SÍ usamos el módulo json, pero solo para ESCRIBIR.
Nunca lo usamos para leer archivos LSON.
"""

import json
import html
from pathlib import Path


# Normalización de errores
def normalizar_error(e):
    """
    Convierte cualquier error (lexico, estructura, matematico) en un dict
    uniforme con las llaves: categoria, lexema, descripcion, fila, columna.
    """
    # Los del lexer y parser tienen .lexema; los del evaluador tienen .operacion.
    lexema = ""
    if hasattr(e, "lexema") and e.lexema:
        lexema = e.lexema
    elif hasattr(e, "operacion") and e.operacion:
        lexema = e.operacion

    return {
        "categoria": getattr(e, "categoria", "DESCONOCIDO"),
        "lexema": lexema,
        "descripcion": getattr(e, "descripcion", str(e)),
        "fila": getattr(e, "fila", 0),
        "columna": getattr(e, "columna", 0),
    }


def unir_errores(errores_lex, errores_est, errores_mat):
    """
    Une las tres listas de errores y las ordena por fila y columna.
    Devuelve una lista de dicts normalizados con 'numero' agregado.
    """
    todos = []
    for lista in (errores_lex, errores_est, errores_mat):
        for e in lista:
            todos.append(normalizar_error(e))

    # Ordenar por posición en el archivo (fila, luego columna)
    todos.sort(key=lambda x: (x["fila"], x["columna"]))

    # Asignar número de orden
    for i, err in enumerate(todos, start=1):
        err["numero"] = i

    return todos


# JSON de errores
def generar_json_errores(errores_normalizados, carnet, ruta_salida):
    """
    Escribe ERRORES_<CARNET>.json con todos los errores detectados.
    """
    contenido = {
        "carnet": carnet,
        "total_errores": len(errores_normalizados),
        "errores": [
            {
                "numero": e["numero"],
                "categoria": e["categoria"],
                "lexema": e["lexema"],
                "descripcion": e["descripcion"],
                "fila": e["fila"],
                "columna": e["columna"],
            }
            for e in errores_normalizados
        ],
    }

    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    # ensure_ascii=False → guarda tildes y ñ tal cual.
    # indent=2 → JSON legible para humanos.
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(contenido, f, ensure_ascii=False, indent=2)

    return ruta


# HTML
def _escapar(texto):
    """Escapa < > & " para que no rompan el HTML."""
    return html.escape(str(texto))


def _tabla_lexemas(tokens):
    """Genera la tabla HTML de lexemas."""
    filas = []
    for i, t in enumerate(tokens, start=1):
        # No mostramos EOF en la tabla: es un token interno, no del archivo.
        if t.tipo == "EOF":
            continue
        # Los textos van entre comillas en el archivo, pero en el reporte
        # los mostramos tal cual el lexema reconocido.
        filas.append(
            "<tr>"
            f"<td>{i}</td>"
            f"<td><code>{_escapar(t.lexema)}</code></td>"
            f"<td>{_escapar(t.tipo)}</td>"
            f"<td>{t.fila}</td>"
            f"<td>{t.columna}</td>"
            "</tr>"
        )
    return (
        "<table>"
        "<thead><tr>"
        "<th>#</th><th>Lexema</th><th>Tipo</th><th>Fila</th><th>Columna</th>"
        "</tr></thead>"
        "<tbody>" + "".join(filas) + "</tbody>"
        "</table>"
    )


def _tabla_errores(errores):
    """Genera la tabla HTML de errores."""
    if not errores:
        return "<p class='ok'>Sin errores detectados.</p>"

    filas = []
    for e in errores:
        filas.append(
            "<tr>"
            f"<td>{e['numero']}</td>"
            f"<td><span class='cat cat-{e['categoria'].lower()}'>{_escapar(e['categoria'])}</span></td>"
            f"<td><code>{_escapar(e['lexema'])}</code></td>"
            f"<td>{_escapar(e['descripcion'])}</td>"
            f"<td>{e['fila']}</td>"
            f"<td>{e['columna']}</td>"
            "</tr>"
        )
    return (
        "<table>"
        "<thead><tr>"
        "<th>#</th><th>Categoría</th><th>Lexema</th>"
        "<th>Descripción</th><th>Fila</th><th>Columna</th>"
        "</tr></thead>"
        "<tbody>" + "".join(filas) + "</tbody>"
        "</table>"
    )


def _tabla_operaciones(resultados):
    """Genera la tabla HTML de operaciones."""
    if not resultados:
        return "<p>No se procesaron operaciones.</p>"

    filas = []
    for r in resultados:
        clase = "ok" if r.estado == "OK" else "err"
        resultado = "—" if r.resultado is None else _formatear_numero(r.resultado)
        filas.append(
            "<tr>"
            f"<td>{r.numero}</td>"
            f"<td>{_escapar(r.operacion)}</td>"
            f"<td><code>{_escapar(r.operandos)}</code></td>"
            f"<td>{resultado}</td>"
            f"<td><span class='estado {clase}'>{_escapar(r.estado)}</span></td>"
            "</tr>"
        )
    return (
        "<table>"
        "<thead><tr>"
        "<th>#</th><th>Operación</th><th>Operandos</th>"
        "<th>Resultado</th><th>Estado</th>"
        "</tr></thead>"
        "<tbody>" + "".join(filas) + "</tbody>"
        "</table>"
    )


def _formatear_numero(v):
    """Evita 9.820000000000001 y 1000.0."""
    if isinstance(v, float):
        if v == int(v):
            return str(int(v))
        return f"{v:.6g}"
    return _escapar(v)


# HTML completo
CSS = """
<style>
  body { font-family: sans-serif; margin: 2rem; color: #222; }
  h1 { border-bottom: 3px solid #c00; padding-bottom: .3rem; }
  h2 { margin-top: 2.5rem; color: #444; }
  table { border-collapse: collapse; width: 100%; margin-top: 1rem; }
  th, td { border: 1px solid #bbb; padding: .4rem .6rem; text-align: left; }
  th { background: #f0f0f0; }
  tr:nth-child(even) td { background: #fafafa; }
  code { background: #f4f4f4; padding: 2px 5px; border-radius: 3px; }
  .ok { color: #070; font-weight: bold; }
  .err { color: #c00; font-weight: bold; }
  .cat { padding: 2px 8px; border-radius: 10px; font-size: .85em; color: #fff; }
  .cat-lexico { background: #c0392b; }
  .cat-estructura { background: #d68910; }
  .cat-matematico { background: #7d3c98; }
  .estado.ok { color: #070; }
  .estado.err { color: #c00; }
  .meta { color: #666; font-size: .95em; margin-bottom: 2rem; }
</style>
"""


def generar_html_resultados(
    ruta_salida,
    carnet,
    nombre_archivo,
    tokens,
    errores_normalizados,
    resultados,
):
    """
    Genera RESULTADOS_<CARNET>.html con las tres tablas.
    """
    resumen = (
        f"<p class='meta'>"
        f"Archivo analizado: <strong>{_escapar(nombre_archivo)}</strong> · "
        f"Carnet: <strong>{_escapar(carnet)}</strong> · "
        f"Tokens: <strong>{sum(1 for t in tokens if t.tipo != 'EOF')}</strong> · "
        f"Errores: <strong>{len(errores_normalizados)}</strong> · "
        f"Operaciones: <strong>{len(resultados)}</strong>"
        f"</p>"
    )

    contenido = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Resultados LSON - {_escapar(carnet)}</title>
{CSS}
</head>
<body>
<h1>Resultados del análisis LSON</h1>
{resumen}

<h2>1. Tabla de lexemas</h2>
{_tabla_lexemas(tokens)}

<h2>2. Tabla de errores</h2>
{_tabla_errores(errores_normalizados)}

<h2>3. Tabla de operaciones</h2>
{_tabla_operaciones(resultados)}

</body>
</html>
"""

    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(contenido)

    return ruta