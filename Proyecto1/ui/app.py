"""
Toda la lógica de análisis está en el paquete lson/. Esta interfaz
solo se encarga de mostrar y pedir datos al usuario.
"""

import subprocess
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from lson.automata import analizar_lson
from lson.evaluador import Evaluador
from lson.arbol import construir_dot, renderizar
from lson.parser_lson import parsear_lson
from lson.reportes import (
    generar_html_resultados,
    generar_json_errores,
    unir_errores,
)

# ---------- Configuración del estudiante ----------
CARNET = "202306420"
NOMBRE = "Tu Nombre Completo"   # ← cámbialo antes de entregar
CURSO = "Lenguajes Formales y de Programación"

# Rutas base (funciona sin importar desde dónde se ejecute)
BASE_DIR = Path(__file__).resolve().parent.parent
SALIDAS_DIR = BASE_DIR / "salidas"
DOCS_DIR = BASE_DIR / "docs"


class AppLSON:
    """Ventana principal de la aplicación."""

    def __init__(self, root):
        self.root = root
        self.root.title(f"Analizador LSON - {CARNET}")
        self.root.geometry("1100x750")

        self.ruta_actual = None         # ruta del archivo abierto
        self.ultimo_analisis = None     # guarda tokens/errores/resultados

        self._crear_menu()
        self._crear_toolbar()
        self._crear_paneles()
        self._crear_status()

    # Construcción de la interfaz
    def _crear_menu(self):
        """Barra de menú con Archivo y Ayuda (PDF 2.6)."""
        menubar = tk.Menu(self.root)

        # --- Menú Archivo ---
        archivo = tk.Menu(menubar, tearoff=0)
        archivo.add_command(label="Abrir", command=self.abrir)
        archivo.add_command(label="Guardar", command=self.guardar)
        archivo.add_command(label="Guardar como...", command=self.guardar_como)
        archivo.add_separator()
        archivo.add_command(label="Analizar", command=self.analizar)
        archivo.add_command(label="Errores", command=self.mostrar_errores)
        archivo.add_separator()
        archivo.add_command(label="Salir", command=self.root.quit)
        menubar.add_cascade(label="Archivo", menu=archivo)

        # --- Menú Ayuda ---
        ayuda = tk.Menu(menubar, tearoff=0)
        ayuda.add_command(
            label="Manual de Usuario",
            command=lambda: self.abrir_documento("Manual_Usuario.pdf"),
        )
        ayuda.add_command(
            label="Manual Técnico",
            command=lambda: self.abrir_documento("Manual_Tecnico.pdf"),
        )
        ayuda.add_separator()
        ayuda.add_command(label="Temas de Ayuda", command=self.temas_ayuda)
        menubar.add_cascade(label="Ayuda", menu=ayuda)

        self.root.config(menu=menubar)

    def _crear_toolbar(self):
        """Botones rápidos debajo del menú."""
        bar = tk.Frame(self.root, bd=1, relief=tk.RAISED)
        bar.pack(side=tk.TOP, fill=tk.X)

        tk.Button(bar, text="Abrir", command=self.abrir).pack(side=tk.LEFT, padx=2, pady=3)
        tk.Button(bar, text="Guardar", command=self.guardar).pack(side=tk.LEFT, padx=2, pady=3)
        tk.Button(bar, text="Analizar", command=self.analizar, bg="#c00", fg="white").pack(side=tk.LEFT, padx=8, pady=3)
        tk.Button(bar, text="Ver reporte HTML", command=self.ver_reporte).pack(side=tk.LEFT, padx=2, pady=3)

        self.lbl_archivo = tk.Label(bar, text="(sin archivo)", fg="gray")
        self.lbl_archivo.pack(side=tk.LEFT, padx=10)

    def _crear_paneles(self):
        """Divide la ventana en editor (arriba) y pestañas (abajo)."""
        paned = tk.PanedWindow(self.root, orient=tk.VERTICAL, sashrelief=tk.RAISED)
        paned.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # --- Editor ---
        frame_editor = tk.Frame(paned)
        self.editor = tk.Text(frame_editor, wrap=tk.NONE, font=("monospace", 10))
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scroll_v = tk.Scrollbar(frame_editor, orient=tk.VERTICAL, command=self.editor.yview)
        scroll_v.pack(side=tk.RIGHT, fill=tk.Y)
        self.editor.config(yscrollcommand=scroll_v.set)

        paned.add(frame_editor, minsize=200)

        # --- Notebook (pestañas) ---
        self.notebook = ttk.Notebook(paned)

        self.tab_lexemas = self._crear_tabla(["#", "Lexema", "Tipo", "Fila", "Columna"],
                                              anchos=[40, 260, 130, 50, 60])
        self.tab_errores = self._crear_tabla(["#", "Categoría", "Lexema", "Descripción", "Fila", "Columna"],
                                              anchos=[40, 110, 120, 350, 50, 60])
        self.tab_operaciones = self._crear_tabla(["#", "Operación", "Operandos", "Resultado", "Estado"],
                                                  anchos=[40, 130, 300, 130, 70])

        self.tab_arbol = tk.Frame(self.notebook)

        self.notebook.add(self.tab_lexemas["frame"], text="Lexemas")
        self.notebook.add(self.tab_errores["frame"], text="Errores")
        self.notebook.add(self.tab_operaciones["frame"], text="Operaciones")
        self.notebook.add(self.tab_arbol, text="Árbol")

        paned.add(self.notebook, minsize=200)

    def _crear_tabla(self, columnas, anchos):
        """Crea una pestaña con un Treeview (tabla) y su scrollbar."""
        frame = tk.Frame(self.notebook)
        tree = ttk.Treeview(frame, columns=columnas, show="headings")
        for col, ancho in zip(columnas, anchos):
            tree.heading(col, text=col)
            tree.column(col, width=ancho)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scroll = tk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        return {"frame": frame, "tree": tree}

    def _crear_status(self):
        """Barra de estado inferior."""
        self.status = tk.Label(self.root, text="Listo", anchor=tk.W, relief=tk.SUNKEN, bd=1)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    # Acciones del menú Archivo
    def abrir(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo LSON",
            filetypes=[("Archivos LSON", "*.lson"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        try:
            with open(ruta, encoding="utf-8") as f:
                contenido = f.read()
        except Exception as e:
            messagebox.showerror("Error al abrir", str(e))
            return

        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", contenido)
        self.ruta_actual = ruta
        self.lbl_archivo.config(text=Path(ruta).name)
        self.status.config(text=f"Abierto: {ruta}")

    def guardar(self):
        if not self.ruta_actual:
            return self.guardar_como()
        try:
            with open(self.ruta_actual, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", "end-1c"))
        except Exception as e:
            messagebox.showerror("Error al guardar", str(e))
            return
        self.status.config(text=f"Guardado: {self.ruta_actual}")

    def guardar_como(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar como",
            defaultextension=".lson",
            filetypes=[("Archivos LSON", "*.lson"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        self.ruta_actual = ruta
        self.lbl_archivo.config(text=Path(ruta).name)
        self.guardar()

    def analizar(self):
        texto = self.editor.get("1.0", "end-1c")
        if not texto.strip():
            messagebox.showwarning("Aviso", "No hay contenido para analizar")
            return

        # 1. Análisis léxico
        tokens, errores_lex = analizar_lson(texto)

        # 2. Análisis sintáctico
        doc, errores_est = parsear_lson(tokens)

        # 3. Evaluación (solo si el parseo no falló)
        resultados, errores_mat, arboles = [], [], []
        if doc is not None:
            ev = Evaluador(doc, tokens)
            resultados, errores_mat, arboles = ev.evaluar()

        # 4. Unir errores
        errores_todos = unir_errores(errores_lex, errores_est, errores_mat)

        # 5. Generar archivos de salida
        SALIDAS_DIR.mkdir(exist_ok=True)

        ruta_json = SALIDAS_DIR / f"ERRORES_{CARNET}.json"
        generar_json_errores(errores_todos, CARNET, ruta_json)

        nombre_archivo = Path(self.ruta_actual).name if self.ruta_actual else "sin_nombre.lson"
        ruta_html = SALIDAS_DIR / f"RESULTADOS_{CARNET}.html"
        generar_html_resultados(
            ruta_html, CARNET, nombre_archivo, tokens, errores_todos, resultados
        )

        ruta_arbol = None
        if arboles:
            titulo = doc.get("Texto", "") if doc else ""
            cf = doc.get("Color-Fondo-Nodo", "Amarillo") if doc else "Amarillo"
            cfu = doc.get("Color-Fuente-Nodo", "Rojo") if doc else "Rojo"
            forma = doc.get("Forma-Nodo", "Circulo") if doc else "Circulo"

            dot = construir_dot(arboles, titulo, cf, cfu, forma)
            ruta_arbol = SALIDAS_DIR / f"RESULTADOS_{CARNET}_arboles.png"
            ok, err = renderizar(dot, ruta_arbol)
            if not ok:
                messagebox.showwarning("Graphviz", err)
                ruta_arbol = None

        # 6. Llenar pestañas
        self._llenar_lexemas(tokens)
        self._llenar_errores(errores_todos)
        self._llenar_operaciones(resultados)
        self._llenar_arbol(arboles, ruta_arbol)

        # 7. Guardar referencia del último análisis
        self.ultimo_analisis = {
            "tokens": tokens,
            "errores": errores_todos,
            "resultados": resultados,
            "arboles": arboles,
            "ruta_arbol": ruta_arbol,
        }

        self.status.config(
            text=f"Análisis: {len(tokens) - 1} tokens | "
                 f"{len(errores_todos)} errores | "
                 f"{len(resultados)} operaciones"
        )

    def mostrar_errores(self):
        if not self.ultimo_analisis:
            messagebox.showinfo("Errores", "Primero debes analizar un archivo")
            return
        if not self.ultimo_analisis["errores"]:
            messagebox.showinfo("Errores", "No se encontraron errores en el último análisis")
            return
        self.notebook.select(self.tab_errores["frame"])

    # Llenado de pestañas
    def _llenar_lexemas(self, tokens):
        tree = self.tab_lexemas["tree"]
        for item in tree.get_children():
            tree.delete(item)
        i = 0
        for t in tokens:
            if t.tipo == "EOF":
                continue
            i += 1
            tree.insert("", tk.END, values=(i, t.lexema, t.tipo, t.fila, t.columna))

    def _llenar_errores(self, errores):
        tree = self.tab_errores["tree"]
        for item in tree.get_children():
            tree.delete(item)
        for e in errores:
            tree.insert("", tk.END, values=(
                e["numero"], e["categoria"], e["lexema"],
                e["descripcion"], e["fila"], e["columna"],
            ))

    def _llenar_operaciones(self, resultados):
        tree = self.tab_operaciones["tree"]
        for item in tree.get_children():
            tree.delete(item)
        for r in resultados:
            res = "—" if r.resultado is None else self._fmt(r.resultado)
            tree.insert("", tk.END, values=(
                r.numero, r.operacion, r.operandos, res, r.estado,
            ))

    def _llenar_arbol(self, arboles, ruta_arbol):
        #Limpiar
        for w in self.tab_arbol.winfo_children():
            w.destroy()

        if not arboles:
            tk.Label(self.tab_arbol, text="No hay árboles para mostrar").pack(pady=20)
            return

        # Representación en texto
        texto = self._arbol_a_texto(arboles)
        txt = tk.Text(self.tab_arbol, height=12, font=("monospace", 10))
        txt.pack(fill=tk.X, padx=5, pady=5)
        txt.insert("1.0", texto)
        txt.config(state=tk.DISABLED)

        #Botón para abrir PNG
        if ruta_arbol and Path(ruta_arbol).exists():
            frame = tk.Frame(self.tab_arbol)
            frame.pack(fill=tk.X, padx=5, pady=5)
            tk.Button(
                frame,
                text="Abrir imagen del árbol",
                command=lambda r=str(ruta_arbol): subprocess.Popen(["xdg-open", r]),
            ).pack(side=tk.LEFT)
            tk.Label(frame, text=f"({ruta_arbol.name})", fg="gray").pack(side=tk.LEFT, padx=10)

    def _arbol_a_texto(self, arboles):
        """Convierte la lista de árboles a texto indentado tipo 'tree'."""
        lineas = []
        for arbol in arboles:
            self._recorrer(arbol, lineas, "", True, True)
            lineas.append("")
        return "\n".join(lineas)

    def _recorrer(self, nodo, lineas, prefijo, es_ultimo, es_raiz=False):
        if es_raiz:
            conector = ""
            nuevo_prefijo = ""
        else:
            conector = "└── " if es_ultimo else "├── "
            nuevo_prefijo = prefijo + ("    " if es_ultimo else "│   ")

        if nodo["tipo"] == "operacion":
            texto = f"{nodo['nombre']} = {self._fmt(nodo['resultado'])}"
        else:
            texto = self._fmt(nodo["valor"])

        lineas.append(prefijo + conector + texto)

        hijos = nodo["hijos"]
        for i, h in enumerate(hijos):
            self._recorrer(h, lineas, nuevo_prefijo, i == len(hijos) - 1)

    @staticmethod
    def _fmt(v):
        if isinstance(v, float) and v == int(v):
            return str(int(v))
        if isinstance(v, float):
            return f"{v:.6g}"
        return str(v)

    # Acciones varias
    def ver_reporte(self):
        ruta = SALIDAS_DIR / f"RESULTADOS_{CARNET}.html"
        if not ruta.exists():
            messagebox.showinfo("Reporte", "Aún no hay reporte. Analiza un archivo primero.")
            return
        subprocess.Popen(["xdg-open", str(ruta)])

    def abrir_documento(self, nombre):
        ruta = DOCS_DIR / nombre
        if not ruta.exists():
            messagebox.showinfo(
                "Documento",
                f"El archivo {nombre} no está disponible en docs/.\n"
                f"Ruta esperada: {ruta}",
            )
            return
        subprocess.Popen(["xdg-open", str(ruta)])

    def temas_ayuda(self):
        messagebox.showinfo(
            "Temas de Ayuda",
            "Analizador Léxico LSON\n"
            "Proyecto 1 - Lenguajes Formales y de Programación\n\n"
            f"Estudiante: {NOMBRE}\n"
            f"Carnet: {CARNET}\n"
            "Universidad de San Carlos de Guatemala\n"
            "Facultad de Ingeniería\n\n"
            f"Curso: {CURSO}\n"
            "Ciclo: Segundo Semestre 2026",
        )


def mostrar_interfaz():
    """Crea la ventana principal y arranca el loop de Tkinter."""
    root = tk.Tk()
    AppLSON(root)
    root.mainloop()