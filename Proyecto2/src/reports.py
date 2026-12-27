import subprocess
from datetime import datetime
import json


class ReportGenerator:
    def __init__(self, modelo):
        self.modelo = modelo

    # 1) DIAGRAMA DE RELACIONES (usa el binario `dot` por subprocess)
    def generar_diagrama(self, ruta_base="diagrama_relaciones", formato="png"):
        """
        Escribe el .dot y llama a `dot` para convertirlo a PNG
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