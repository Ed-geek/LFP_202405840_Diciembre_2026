import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from .lexer import Lexer
from .parser import Parser
from .validator import Validator
from .reports import ReportGenerator, exportar_errores_json

CARNET = "202405840"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Analizador .agent — Proyecto 2 LFP")
        self.geometry("1200x750")

        # Estado de la sesión
        self.ruta_archivo = None
        self.modelo_actual = None
        self.errores_actuales = []
        self.ruta_diagrama_actual = None
        self._imagen_diagrama = None   # ref. viva para que Tk no la borre

        self._crear_menu()
        self._crear_toolbar()
        self._crear_notebook()
        self._crear_statusbar()

        # Atajos de teclado
        self.bind("<Control-o>", lambda e: self.abrir_archivo())
        self.bind("<Control-s>", lambda e: self.guardar_archivo())
        self.bind("<Control-S>", lambda e: self.guardar_como())
        self.bind("<F5>",        lambda e: self.analizar())

        self.protocol("WM_DELETE_WINDOW", self._salir)

    # ------------------------------------------------------------------
    # CONSTRUCCIÓN DE LA UI
    # ------------------------------------------------------------------
    def _crear_menu(self):
        menubar = tk.Menu(self)

        archivo = tk.Menu(menubar, tearoff=0)
        archivo.add_command(label="Abrir...",       command=self.abrir_archivo)
        archivo.add_command(label="Guardar",        command=self.guardar_archivo)
        archivo.add_command(label="Guardar como...",command=self.guardar_como)
        archivo.add_separator()
        archivo.add_command(label="Salir",          command=self._salir)
        menubar.add_cascade(label="Archivo", menu=archivo)

        analisis = tk.Menu(menubar, tearoff=0)
        analisis.add_command(label="Analizar", command=self.analizar)
        menubar.add_cascade(label="Análisis", menu=analisis)

        exportar = tk.Menu(menubar, tearoff=0)
        exportar.add_command(label="Diagrama (PNG)",     command=self._exportar_diagrama)
        exportar.add_command(label="Reporte de tareas (HTML)", command=self._exportar_tareas)
        exportar.add_command(label="Resumen general (HTML)",   command=self._exportar_resumen)
        exportar.add_command(label="Errores (JSON)",     command=self._exportar_errores)
        menubar.add_cascade(label="Exportar", menu=exportar)

        self.config(menu=menubar)

    def _crear_toolbar(self):
        barra = ttk.Frame(self)
        barra.pack(side=tk.TOP, fill=tk.X, padx=6, pady=4)

        ttk.Button(barra, text="Abrir",         command=self.abrir_archivo).pack(side=tk.LEFT, padx=2)
        ttk.Button(barra, text="Guardar",       command=self.guardar_archivo).pack(side=tk.LEFT, padx=2)
        ttk.Button(barra, text="Guardar como",  command=self.guardar_como).pack(side=tk.LEFT, padx=2)
        ttk.Separator(barra, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(barra, text="▶ Analizar (F5)", command=self.analizar).pack(side=tk.LEFT, padx=2)

    def _crear_notebook(self):
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)

        # --- Editor ---
        self.tab_editor = ttk.Frame(self.nb)
        self.nb.add(self.tab_editor, text="Editor")
        self.txt_editor = tk.Text(self.tab_editor, wrap=tk.NONE,
                                  font=("Courier New", 11), undo=True)
        self.txt_editor.pack(fill=tk.BOTH, expand=True)

        # --- Tokens ---
        self.tab_tokens = ttk.Frame(self.nb)
        self.nb.add(self.tab_tokens, text="Tokens")
        cols_t = ("token", "lexema", "fila", "columna")
        self.trv_tokens = ttk.Treeview(self.tab_tokens, columns=cols_t, show="headings")
        for c, w in zip(cols_t, (120, 220, 60, 80)):
            self.trv_tokens.heading(c, text=c.capitalize())
            self.trv_tokens.column(c, width=w, anchor="w")
        self.trv_tokens.pack(fill=tk.BOTH, expand=True)

        # --- Errores ---
        self.tab_errores = ttk.Frame(self.nb)
        self.nb.add(self.tab_errores, text="Errores")
        cols_e = ("categoria", "lexema", "descripcion", "fila", "columna")
        self.trv_errores = ttk.Treeview(self.tab_errores, columns=cols_e, show="headings")
        for c, w in zip(cols_e, (100, 120, 420, 60, 80)):
            self.trv_errores.heading(c, text=c.capitalize())
            self.trv_errores.column(c, width=w, anchor="w")
        self.trv_errores.pack(fill=tk.BOTH, expand=True)

        # --- Diagrama ---
        self.tab_diagrama = ttk.Frame(self.nb)
        self.nb.add(self.tab_diagrama, text="Diagrama")
        self.lbl_diagrama = ttk.Label(
            self.tab_diagrama,
            text="(sin diagrama — analiza un archivo válido)"
        )
        self.lbl_diagrama.pack(fill=tk.BOTH, expand=True)

        # --- Tareas ---
        self.tab_tareas = ttk.Frame(self.nb)
        self.nb.add(self.tab_tareas, text="Tareas")
        cols_ta = ("id", "descripcion", "responsable", "organizacion")
        self.trv_tareas = ttk.Treeview(self.tab_tareas, columns=cols_ta, show="headings")
        for c, w in zip(cols_ta, (120, 360, 140, 160)):
            self.trv_tareas.heading(c, text=c.capitalize())
            self.trv_tareas.column(c, width=w, anchor="w")
        self.trv_tareas.pack(fill=tk.BOTH, expand=True)

        # --- Resumen ---
        self.tab_resumen = ttk.Frame(self.nb)
        self.nb.add(self.tab_resumen, text="Resumen")
        self.txt_resumen = tk.Text(self.tab_resumen, wrap=tk.WORD,
                                   font=("Courier New", 10))
        self.txt_resumen.pack(fill=tk.BOTH, expand=True)
        self.txt_resumen.config(state=tk.DISABLED)

    def _crear_statusbar(self):
        self.var_estado = tk.StringVar(value="Listo.")
        ttk.Label(self, textvariable=self.var_estado, anchor="w",
                  relief=tk.SUNKEN, padding=(6, 2)).pack(side=tk.BOTTOM, fill=tk.X)

    # ACCIONES DE ARCHIVO
    def abrir_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo .agent",
            filetypes=[("Archivos .agent", "*.agent"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
        except Exception as e:
            messagebox.showerror("Error al abrir", str(e))
            return

        self.txt_editor.delete("1.0", tk.END)
        self.txt_editor.insert("1.0", contenido)
        self.ruta_archivo = ruta
        self.title(f"Analizador .agent — {os.path.basename(ruta)}")
        self.var_estado.set(f"Abierto: {ruta}")

    def guardar_archivo(self):
        if self.ruta_archivo is None:
            self.guardar_como()
            return
        self._guardar_en(self.ruta_archivo)

    def guardar_como(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar como",
            defaultextension=".agent",
            filetypes=[("Archivos .agent", "*.agent")],
        )
        if not ruta:
            return
        self._guardar_en(ruta)
        self.ruta_archivo = ruta
        self.title(f"Analizador .agent — {os.path.basename(ruta)}")

    def _guardar_en(self, ruta):
        try:
            contenido = self.txt_editor.get("1.0", tk.END)
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(contenido)
            self.var_estado.set(f"Guardado en: {ruta}")
        except Exception as e:
            messagebox.showerror("Error al guardar", str(e))

    # ANÁLISIS
    def analizar(self):
        contenido = self.txt_editor.get("1.0", tk.END)
        if not contenido.strip():
            messagebox.showinfo("Analizar",
                                "El editor está vacío. Abre o escribe un archivo .agent.")
            return

        # --- Pipeline completo ---
        tokens, err_lex = Lexer(contenido).analizar()
        modelo, err_sin = Parser(tokens).analizar()
        err_con = Validator(modelo).validar()
        todos = err_lex + err_sin + err_con

        self.modelo_actual = modelo
        self.errores_actuales = todos

        # Poblar tablas
        self._poblar_tokens(tokens)
        self._poblar_errores(todos)

        # --- Con errores: NO se generan reportes ---
        if todos:
            self._limpiar_reportes()
            try:
                ruta_err = f"ERRORES_{CARNET}.json"
                exportar_errores_json(todos, ruta_err, CARNET)
                self.var_estado.set(
                    f"Análisis con {len(todos)} error(es). "
                    f"Errores exportados a {ruta_err}"
                )
            except Exception as e:
                self.var_estado.set(f"Análisis con errores. Falló exportar JSON: {e}")
            return

        # --- Sin errores: 3 reportes ---
        self._poblar_tareas_y_resumen(modelo)
        self._generar_y_mostrar_diagrama(modelo)

        self.var_estado.set(
            f"Análisis correcto: {len(modelo.organizaciones)} org(s), "
            f"{len(modelo.agentes)} agente(s), "
            f"{len(modelo.relaciones)} relación(es), "
            f"{len(modelo.tareas)} tarea(s)."
        )

    # POBLAR TABLAS
    def _poblar_tokens(self, tokens):
        for it in self.trv_tokens.get_children():
            self.trv_tokens.delete(it)
        for t in tokens:
            self.trv_tokens.insert("", "end",
                                   values=(t.tipo, t.lexema, t.fila, t.columna))

    def _poblar_errores(self, errores):
        for it in self.trv_errores.get_children():
            self.trv_errores.delete(it)
        for e in errores:
            self.trv_errores.insert("", "end",
                                    values=(e.categoria, e.lexema,
                                            e.descripcion, e.fila, e.columna))

    def _poblar_tareas_y_resumen(self, modelo):
        # --- Tareas ---
        for it in self.trv_tareas.get_children():
            self.trv_tareas.delete(it)
        agentes_por_id = {a.id: a for a in modelo.agentes}
        orgs_por_id = {o.id: o for o in modelo.organizaciones}
        for t in modelo.tareas:
            ag = agentes_por_id.get(t.asignada_a)
            org = orgs_por_id.get(ag.organizacion_id) if ag else None
            self.trv_tareas.insert("", "end", values=(
                t.id, t.descripcion,
                ag.nombre if ag else "?",
                org.nombre if org else "?",
            ))

        # --- Resumen ---
        agentes_por_org = {o.id: 0 for o in modelo.organizaciones}
        for a in modelo.agentes:
            if a.organizacion_id in agentes_por_org:
                agentes_por_org[a.organizacion_id] += 1

        tareas_por_agente = {a.id: 0 for a in modelo.agentes}
        for t in modelo.tareas:
            if t.asignada_a in tareas_por_agente:
                tareas_por_agente[t.asignada_a] += 1

        total_com = sum(1 for r in modelo.relaciones if r.tipo == "COMUNICA")
        total_sup = sum(1 for r in modelo.relaciones if r.tipo == "SUPERVISA")

        self.txt_resumen.config(state=tk.NORMAL)
        self.txt_resumen.delete("1.0", tk.END)
        self.txt_resumen.insert(tk.END, "=== RESUMEN GENERAL ===\n\n")
        self.txt_resumen.insert(tk.END, f"Organizaciones: {len(modelo.organizaciones)}\n")
        self.txt_resumen.insert(tk.END, f"Agentes: {len(modelo.agentes)}\n")
        self.txt_resumen.insert(tk.END, f"Tareas: {len(modelo.tareas)}\n")
        self.txt_resumen.insert(tk.END, f"Supervisiones: {total_sup}\n")
        self.txt_resumen.insert(tk.END, f"Comunicaciones: {total_com}\n\n")

        self.txt_resumen.insert(tk.END, "--- Agentes por organización ---\n")
        for o in modelo.organizaciones:
            self.txt_resumen.insert(tk.END,
                                    f"  {o.id} ({o.nombre}): {agentes_por_org[o.id]}\n")
        self.txt_resumen.insert(tk.END, "\n")

        self.txt_resumen.insert(tk.END, "--- Tareas por agente ---\n")
        for a in modelo.agentes:
            self.txt_resumen.insert(tk.END,
                                    f"  {a.id} ({a.nombre}): {tareas_por_agente[a.id]}\n")
        self.txt_resumen.insert(tk.END, "\n")

        sin_tareas = [a for a in modelo.agentes if tareas_por_agente[a.id] == 0]
        self.txt_resumen.insert(tk.END, "--- Agentes sin tareas ---\n")
        if sin_tareas:
            for a in sin_tareas:
                self.txt_resumen.insert(tk.END, f"  {a.id} ({a.nombre})\n")
        else:
            self.txt_resumen.insert(tk.END, "  (ninguno)\n")

        self.txt_resumen.config(state=tk.DISABLED)

    # DIAGRAMA
    def _generar_y_mostrar_diagrama(self, modelo):
        try:
            os.makedirs("salida", exist_ok=True)
            gen = ReportGenerator(modelo)
            ruta_png = gen.generar_diagrama("salida/diagrama_relaciones", formato="png")
            self.ruta_diagrama_actual = ruta_png

            # Mostrar en la pestaña. Si Tk no soporta PNG, mostramos solo la ruta.
            try:
                self._imagen_diagrama = tk.PhotoImage(file=ruta_png)
                self.lbl_diagrama.config(image=self._imagen_diagrama, text="")
            except Exception as e:
                self.lbl_diagrama.config(
                    image="",
                    text=f"Diagrama generado en:\n{ruta_png}\n\n"
                         f"(No se pudo mostrar en la GUI: {e})",
                )
        except Exception as e:
            self.lbl_diagrama.config(text=f"No se pudo generar el diagrama: {e}")
            self.ruta_diagrama_actual = None

    def _limpiar_reportes(self):
        for it in self.trv_tareas.get_children():
            self.trv_tareas.delete(it)
        self.txt_resumen.config(state=tk.NORMAL)
        self.txt_resumen.delete("1.0", tk.END)
        self.txt_resumen.config(state=tk.DISABLED)
        self.lbl_diagrama.config(image="",
                                 text="(sin diagrama — el archivo tiene errores)")
        self._imagen_diagrama = None
        self.ruta_diagrama_actual = None

    # EXPORTAR
    def _exportar_diagrama(self):
        if not self.ruta_diagrama_actual or not os.path.exists(self.ruta_diagrama_actual):
            messagebox.showinfo("Exportar",
                                "No hay diagrama. Analiza un archivo válido primero.")
            return
        ruta = filedialog.asksaveasfilename(
            title="Guardar diagrama",
            defaultextension=".png",
            filetypes=[("Imagen PNG", "*.png")],
        )
        if not ruta:
            return
        try:
            shutil.copy(self.ruta_diagrama_actual, ruta)
            self.var_estado.set(f"Diagrama exportado: {ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _exportar_tareas(self):
        if self.modelo_actual is None or self.errores_actuales:
            messagebox.showinfo("Exportar",
                                "Analiza un archivo válido primero.")
            return
        ruta = filedialog.asksaveasfilename(
            title="Guardar reporte de tareas",
            defaultextension=".html",
            filetypes=[("HTML", "*.html")],
        )
        if not ruta:
            return
        try:
            ReportGenerator(self.modelo_actual).generar_reporte_tareas_html(ruta)
            self.var_estado.set(f"Reporte de tareas: {ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _exportar_resumen(self):
        if self.modelo_actual is None or self.errores_actuales:
            messagebox.showinfo("Exportar",
                                "Analiza un archivo válido primero.")
            return
        ruta = filedialog.asksaveasfilename(
            title="Guardar resumen",
            defaultextension=".html",
            filetypes=[("HTML", "*.html")],
        )
        if not ruta:
            return
        try:
            ReportGenerator(self.modelo_actual).generar_resumen_html(ruta)
            self.var_estado.set(f"Resumen: {ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _exportar_errores(self):
        if not self.errores_actuales:
            messagebox.showinfo("Exportar", "No hay errores para exportar.")
            return
        ruta = filedialog.asksaveasfilename(
            title="Guardar errores",
            defaultextension=".json",
            initialfile=f"ERRORES_{CARNET}.json",
            filetypes=[("JSON", "*.json")],
        )
        if not ruta:
            return
        try:
            exportar_errores_json(self.errores_actuales, ruta, CARNET)
            self.var_estado.set(f"Errores: {ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _salir(self):
        self.destroy()


def main():
    app = App()
    app.mainloop()