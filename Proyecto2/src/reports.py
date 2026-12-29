import subprocess
from datetime import datetime
import json


class ReportGenerator:
    def __init__(self, modelo):
        self.modelo = modelo

    # 1) DIAGRAMA DE RELACIONES (usa el binario `dot` por subprocess)
    def generar_diagrama(self, ruta_base="diagrama_relaciones", formato="png"):
        """
        Escribe el .dot y llama a `dot` para convertirlo a PNG.
        """
        lineas = []
        lineas.append('digraph agentes {')
        lineas.append('  rankdir=TB;')
        lineas.append('  node [shape=box, style="rounded,filled", fillcolor="#f4f4f4", fontname="Helvetica"];')
        lineas.append('  edge [fontname="Helvetica"];')

        # Agrupar por organización usando subgrafos cluster_*
        for org in self.modelo.organizaciones:
            lineas.append(f'  subgraph cluster_{org.id} {{')
            lineas.append(f'    label="{org.nombre} ({org.id})";')
            lineas.append('    style=dashed; color=gray;')
            for ag in self.modelo.agentes:
                if ag.organizacion_id == org.id:
                    lineas.append(
                        f'    "{ag.id}" [label="{ag.nombre}\\n({ag.id})"];'
                    )
            lineas.append('  }')

        # Agentes cuya organización no existe (defensivo)
        ids_orgs = {o.id for o in self.modelo.organizaciones}
        for ag in self.modelo.agentes:
            if ag.organizacion_id not in ids_orgs:
                lineas.append(
                    f'  "{ag.id}" [label="{ag.nombre}\\n({ag.id})"];'
                )

        # Relaciones
        for r in self.modelo.relaciones:
            if r.tipo == "SUPERVISA":
                lineas.append(
                    f'  "{r.origen}" -> "{r.destino}" '
                    '[style=solid, color=black, penwidth=1.6];'
                )
            elif r.tipo == "COMUNICA":
                lineas.append(
                    f'  "{r.origen}" -> "{r.destino}" '
                    '[style=dashed, color=blue, penwidth=1.2];'
                )

        # Leyenda
        lineas.append(
            '  labelloc="b";\n'
            '  label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="12"><TR>'
            '<TD><FONT POINT-SIZE="14">━━━━</FONT></TD>'
            '<TD><FONT POINT-SIZE="12">Supervisión</FONT></TD>'
            '<TD>   </TD>'
            '<TD><FONT POINT-SIZE="14">- - - -</FONT></TD>'
            '<TD><FONT POINT-SIZE="12">Comunicación</FONT></TD>'
            '</TR></TABLE>>;'
        )
        lineas.append('}')

        texto_dot = "\n".join(lineas)

        # Escribir el .dot
        ruta_dot = f"{ruta_base}.dot"
        with open(ruta_dot, "w", encoding="utf-8") as f:
            f.write(texto_dot)

        # Llamar a `dot` para convertirlo
        ruta_salida = f"{ruta_base}.{formato}"
        resultado = subprocess.run(
            ["dot", f"-T{formato}", ruta_dot, "-o", ruta_salida],
            capture_output=True, text=True
        )

        if resultado.returncode != 0:
            raise RuntimeError(f"dot falló: {resultado.stderr}")

        return ruta_salida

    # 2) REPORTE DE TAREAS (HTML)
    def generar_reporte_tareas_html(self, ruta_html="reporte_tareas.html"):
        agentes_por_id = {a.id: a for a in self.modelo.agentes}
        orgs_por_id = {o.id: o for o in self.modelo.organizaciones}

        filas = []
        for t in self.modelo.tareas:
            ag = agentes_por_id.get(t.asignada_a)
            org = orgs_por_id.get(ag.organizacion_id) if ag else None
            filas.append(
                "<tr>"
                f"<td>{self._esc(t.id)}</td>"
                f"<td>{self._esc(t.descripcion)}</td>"
                f"<td>{self._esc(ag.nombre) if ag else '?'}</td>"
                f"<td>{self._esc(org.nombre) if org else '?'}</td>"
                "</tr>"
            )

        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Reporte de tareas</title>
<style>
  body {{ font-family: sans-serif; margin: 2em; }}
  h1 {{ color: #333; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ border: 1px solid #ccc; padding: 6px 10px; text-align: left; }}
  th {{ background: #eee; }}
  tr:nth-child(even) {{ background: #f9f9f9; }}
</style>
</head>
<body>
<h1>Reporte de asignación de tareas</h1>
<table>
<thead>
  <tr>
    <th>Identificador</th>
    <th>Descripción</th>
    <th>Agente responsable</th>
    <th>Organización</th>
  </tr>
</thead>
<tbody>{''.join(filas)}</tbody>
</table>
</body>
</html>"""

        with open(ruta_html, "w", encoding="utf-8") as f:
            f.write(html)
        return ruta_html

    # 3) RESUMEN GENERAL (HTML)
    def generar_resumen_html(self, ruta_html="resumen_general.html"):
        agentes_por_org = {o.id: 0 for o in self.modelo.organizaciones}
        for a in self.modelo.agentes:
            if a.organizacion_id in agentes_por_org:
                agentes_por_org[a.organizacion_id] += 1

        tareas_por_agente = {a.id: 0 for a in self.modelo.agentes}
        for t in self.modelo.tareas:
            if t.asignada_a in tareas_por_agente:
                tareas_por_agente[t.asignada_a] += 1

        agentes_sin_tareas = [
            a for a in self.modelo.agentes
            if tareas_por_agente.get(a.id, 0) == 0
        ]
        total_comunicaciones = sum(
            1 for r in self.modelo.relaciones if r.tipo == "COMUNICA")
        total_supervisiones = sum(
            1 for r in self.modelo.relaciones if r.tipo == "SUPERVISA")

        filas_org = "".join(
            f"<tr><td>{self._esc(o.id)}</td>"
            f"<td>{self._esc(o.nombre)}</td>"
            f"<td>{agentes_por_org[o.id]}</td></tr>"
            for o in self.modelo.organizaciones
        )

        filas_ag = "".join(
            f"<tr><td>{self._esc(a.id)}</td>"
            f"<td>{self._esc(a.nombre)}</td>"
            f"<td>{tareas_por_agente.get(a.id, 0)}</td></tr>"
            for a in self.modelo.agentes
        )

        if agentes_sin_tareas:
            lista_sin = "<ul>" + "".join(
                f"<li>{self._esc(a.id)} — {self._esc(a.nombre)}</li>"
                for a in agentes_sin_tareas
            ) + "</ul>"
        else:
            lista_sin = "<p>Todos los agentes tienen al menos una tarea.</p>"

        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Resumen general</title>
<style>
  body {{ font-family: sans-serif; margin: 2em; }}
  h1, h2 {{ color: #333; }}
  table {{ border-collapse: collapse; width: 100%; margin-bottom: 2em; }}
  th, td {{ border: 1px solid #ccc; padding: 6px 10px; text-align: left; }}
  th {{ background: #eee; }}
  .stat {{ display: inline-block; background: #eef;
           padding: 10px 20px; margin: 0 10px 10px 0; border-radius: 6px; }}
  .stat b {{ font-size: 1.4em; }}
</style>
</head>
<body>
<h1>Resumen general</h1>

<div class="stat">Organizaciones<br><b>{len(self.modelo.organizaciones)}</b></div>
<div class="stat">Agentes<br><b>{len(self.modelo.agentes)}</b></div>
<div class="stat">Tareas<br><b>{len(self.modelo.tareas)}</b></div>
<div class="stat">Comunicaciones<br><b>{total_comunicaciones}</b></div>
<div class="stat">Supervisiones<br><b>{total_supervisiones}</b></div>

<h2>Agentes por organización</h2>
<table>
<thead><tr><th>ID</th><th>Nombre</th><th># Agentes</th></tr></thead>
<tbody>{filas_org}</tbody>
</table>

<h2>Tareas por agente</h2>
<table>
<thead><tr><th>ID</th><th>Nombre</th><th># Tareas</th></tr></thead>
<tbody>{filas_ag}</tbody>
</table>

<h2>Agentes sin tareas</h2>
{lista_sin}
</body>
</html>"""

        with open(ruta_html, "w", encoding="utf-8") as f:
            f.write(html)
        return ruta_html

    # Utilidad: escapar HTML básico
    @staticmethod
    def _esc(texto):
        return (texto
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;"))


# Exportación de errores a JSON (fuera de la clase porque se usa
# cuando NO hay modelo válido)
def exportar_errores_json(errores, ruta_json, carnet):
    """
    Serializa la lista de errores a JSON.
    Nota: `json` se usa SOLO para ESCRIBIR errores (permitido por el PDF).
    NO se usa para leer .agent.
    """
    datos = {
        "carnet": carnet,
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "total_errores": len(errores),
        "errores": [
            {
                "categoria": e.categoria,
                "lexema": e.lexema,
                "descripcion": e.descripcion,
                "fila": e.fila,
                "columna": e.columna,
            }
            for e in errores
        ],
    }
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return ruta_json