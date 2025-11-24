"""
gui/main_app.py

Módulo principal de la interfaz gráfica de usuario (GUI) de la aplicación.
Implementa la ventana principal y toda la lógica de presentación usando
CustomTkinter para una interfaz moderna.

Componentes principales:
    - App: Clase principal de la aplicación que extiende CTk
    - InventarioTab: Widget que representa una pestaña con un inventario
    - Funciones de utilidad para normalización y exportación

Patrón de diseño: MVC (Model-View-Controller) - Esta es la capa View/Controller

Características:
    - Interfaz con múltiples pestañas para diferentes inventarios
    - Escaneo de códigos en tiempo real
    - Sistema de backup/restauración automático
    - Exportación de reportes a Excel
    - Manejo de concurrencia con threads para operaciones no bloqueantes
"""

import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
import threading
import queue
import os
import json
import pandas as pd
import openpyxl
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from system.audit import logger   
from core.data.validator import cargar_inventario_excel, normalizar_codigo
from core.logic.comparer import Escaner
from core.logic.reporter import exportar_resultados_completo

# Archivo donde se guarda el backup automático de la sesión
BACKUP_FILE = "backup_inventarios.json"


class InventarioTab:
    """
    Widget que representa una pestaña individual con un inventario.
    
    Esta clase encapsula la visualización y gestión de un inventario
    específico dentro de una pestaña del Notebook principal. Proporciona
    una interfaz TreeView para mostrar artículos y su estado de escaneo,
    y mantiene un objeto Escaner para rastrear los escaneos realizados.
    
    Attributes:
        inventario: Objeto Inventario con los datos base
        escaner: Objeto Escaner para rastrear códigos escaneados
        frame: Frame contenedor de CustomTkinter
        tree: Widget TreeView que muestra los artículos
    
    Patrón de diseño: Composite (componente del Notebook principal)
    """
    def __init__(self, parent, inventario):
        """
        Inicializa una nueva pestaña de inventario.
        
        Args:
            parent: Widget padre (Notebook) donde se agregará esta pestaña
            inventario: Objeto Inventario con los artículos a mostrar
        """
        self.inventario = inventario
        self.escaner = Escaner(inventario)

        self.frame = ctk.CTkFrame(parent)
        self.tree = ttk.Treeview(self.frame, columns=("codigo", "descripcion", "base", "escaneado"), show="headings")
        self.tree.pack(fill="both", expand=True)

        self.tree.heading("codigo", text="Código")
        self.tree.heading("descripcion", text="Descripción")
        self.tree.heading("base", text="Cantidad Base")
        self.tree.heading("escaneado", text="Escaneados")

        self.tree.column("codigo", width=120)
        self.tree.column("descripcion", width=400)
        self.tree.column("base", width=100, anchor="center")
        self.tree.column("escaneado", width=100, anchor="center")

        self.tree.tag_configure("rojo", foreground="red")
        self.tree.tag_configure("verde", foreground="green")
        self.tree.tag_configure("amarillo", foreground="orange")

        self.cargar_datos()

    def cargar_datos(self):
        """
        Carga los datos del inventario en el TreeView.
        
        Limpia el TreeView actual y recarga todos los artículos del inventario
        con cantidad escaneada inicial en 0. Todos los artículos comienzan
        marcados como "rojo" (faltantes).
        """
        self.tree.delete(*self.tree.get_children())
        for art in self.inventario.articulos:
            self.tree.insert("", "end",
                             values=(art.codigo, art.descripcion, art.cantidad, 0),
                             tags=("rojo",))  # Inicialmente todos son faltantes (rojo)

    def actualizar_codigo(self, codigo):
        """
        Actualiza el estado de un código escaneado en el TreeView.
        
        Este método se llama cuando se escanea un código. Normaliza el código,
        verifica si existe en el inventario, actualiza el escaner y modifica
        la visualización del TreeView con el nuevo estado (color y cantidad).
        
        Args:
            codigo (str): Código del artículo escaneado
        
        Returns:
            bool: True si el código fue encontrado y actualizado,
                  False si el código no existe en el inventario
        """
        codigo = normalizar_codigo(codigo)
        codigos = {art.codigo for art in self.inventario.articulos}
        if codigo not in codigos:
            return False
        self.escaner.escanear(codigo)
        for item in self.tree.get_children():
            vals = self.tree.item(item, "values")
            if vals[0] == codigo:
                base = int(vals[2])
                escaneado = self.escaner.encontrados.get(codigo, 0)
                tag = self._definir_color(base, escaneado)
                self.tree.item(item, values=(vals[0], vals[1], base, escaneado), tags=(tag,))
                break
        return True

    def _definir_color(self, base, escaneado):
        """
        Determina el color de visualización según el estado del artículo.
        
        Implementa la estrategia de colores:
        - Rojo: Faltante (escaneado < base)
        - Verde: Completo (escaneado == base)
        - Amarillo: Sobrante (escaneado > base)
        
        Args:
            base (int): Cantidad esperada según el inventario
            escaneado (int): Cantidad escaneada hasta el momento
        
        Returns:
            str: Nombre del tag de color ("rojo", "verde", "amarillo")
        
        Patrón de diseño: Strategy (estrategia de colorización)
        """
        if escaneado < base:
            return "rojo"      # Faltante
        elif escaneado == base:
            return "verde"     # Completo
        else:
            return "amarillo"  # Sobrante

    def exportar(self, path):
        exportar_resultados_completo(self.escaner, self.frame.master.master.no_encontrados_contador, path)


class App(ctk.CTk):
    """
    Clase principal de la aplicación de escritorio.
    
    Extiende CustomTkinter CTk para crear la ventana principal de la aplicación.
    Gestiona múltiples inventarios en pestañas, el escaneo de códigos, la
    exportación de reportes y el sistema de backup/restauración.
    
    Características principales:
        - Gestión de múltiples inventarios (pestañas)
        - Escaneo de códigos en tiempo real con threads
        - Exportación de reportes a Excel
        - Sistema de backup automático
        - Panel de códigos no encontrados
        - Atajos de teclado para incrementar/decrementar cantidades
    
    Attributes:
        inventarios_tabs (dict): Diccionario que mapea nombres de inventarios a objetos InventarioTab
        queue (queue.Queue): Cola para comunicación thread-safe entre threads
        no_encontrados_contador (dict): Diccionario de códigos no encontrados y sus cantidades
    
    Patrón de diseño: Facade (proporciona interfaz unificada), MVC Controller
    """
    def __init__(self):
        """
        Inicializa la aplicación principal y configura la interfaz gráfica.
        
        Configura la ventana, crea los widgets principales, establece los
        bindings de teclado y configura el sistema de backup automático.
        """
        super().__init__()
        self.title("Chekeo Camion")
        self.geometry("1600x900")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.inventarios_tabs = {}
        self.queue = queue.Queue()
        self.no_encontrados_contador = {}

        logger.info("Aplicación iniciada correctamente ✅")

        frame_top = ctk.CTkFrame(self)
        frame_top.pack(fill="x", padx=10, pady=10)

        self.btn_abrir = ctk.CTkButton(frame_top, text="Abrir Manifiestos Excel", command=self.abrir_manifiestos)
        self.btn_abrir.pack(side="left", padx=5)

        self.entry_codigo = ctk.CTkEntry(frame_top, placeholder_text="Ingrese código para escanear", width=300)
        self.entry_codigo.pack(side="left", padx=(5, 2))
        self.entry_codigo.bind("<Return>", self.iniciar_escaneo_thread)

        self.btn_exportar = ctk.CTkButton(frame_top, text="Exportar Inventario Actual", command=self.exportar_actual)
        self.btn_exportar.pack(side="left", padx=5)

        self.btn_exportar_todos = ctk.CTkButton(frame_top, text="Exportar Todos", command=self.exportar_todos_manifiestos)
        self.btn_exportar_todos.pack(side="left", padx=5)

        self.btn_match_todo = ctk.CTkButton(frame_top, text="Match Todo", command=self.match_todo)
        self.btn_match_todo.pack(side="left", padx=5)

        self.btn_incrementar = ctk.CTkButton(frame_top, text="+", width=30, command=self.incrementar_cantidad)
        self.btn_incrementar.pack(side="left", padx=2)

        self.btn_decrementar = ctk.CTkButton(frame_top, text="−", width=30, command=self.decrementar_cantidad)
        self.btn_decrementar.pack(side="left", padx=2)

        self.lbl_feedback = ctk.CTkLabel(frame_top, text="", text_color="white", width=150, anchor="w")
        self.lbl_feedback.pack(side="left", padx=(10, 5))

        frame_main = ctk.CTkFrame(self)
        frame_main.pack(fill="both", expand=True, padx=10, pady=10)

        self.notebook = ttk.Notebook(frame_main)
        self.notebook.pack(side="left", fill="both", expand=True, padx=(0, 5))

        frame_derecha = ctk.CTkFrame(frame_main, width=400)
        frame_derecha.pack(side="left", fill="y")

        label_no_encontrados = ctk.CTkLabel(frame_derecha, text="Códigos No Encontrados ")
        label_no_encontrados.pack(pady=5)

        self.tree_no_encontrados = ttk.Treeview(frame_derecha, columns=("codigo", "cantidad"), show="headings", height=30)
        self.tree_no_encontrados.pack(fill="both", expand=True, padx=5, pady=5)

        self.tree_no_encontrados.heading("codigo", text="Código")
        self.tree_no_encontrados.heading("cantidad", text="Cantidad")

        self.tree_no_encontrados.column("codigo", width=200)
        self.tree_no_encontrados.column("cantidad", width=100, anchor="center")

        self.tree_no_encontrados.tag_configure("verde", foreground="green")
        self.tree_no_encontrados.tag_configure("rojo", foreground="red")

        self.after(100, self.procesar_queue)

        self.bind_all("<Control-c>", self.copiar_codigo)
        self.bind_all("<Key-plus>", lambda e: self.incrementar_cantidad())
        self.bind_all("<Key-KP_Add>", lambda e: self.incrementar_cantidad())
        self.bind_all("<Key-minus>", lambda e: self.decrementar_cantidad())
        self.bind_all("<Key-KP_Subtract>", lambda e: self.decrementar_cantidad())

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.after(100, self.intentar_cargar_backup)

    def abrir_manifiestos(self):
        paths = filedialog.askopenfilenames(filetypes=[("Excel files", "*.xls *.xlsx")])
        if not paths:
            return
        for path in paths:
            try:
                inventario = cargar_inventario_excel(path)
                tab = InventarioTab(self.notebook, inventario)
                nombre = inventario.nombre or os.path.basename(path)
                self.inventarios_tabs[nombre] = tab
                self.notebook.add(tab.frame, text=nombre)
                logger.info(f"Manifiesto cargado: {nombre} con {len(inventario.articulos)} artículos")
            except Exception as e:
                logger.exception(f"Error al cargar manifiesto {path}: {e}")
                messagebox.showerror("Error", f"No se pudo cargar el archivo {os.path.basename(path)}")

    def iniciar_escaneo_thread(self, event=None):
        codigo = self.entry_codigo.get().strip()
        if not codigo:
            return
        self.entry_codigo.delete(0, "end")
        threading.Thread(target=self.escaneo_codigo, args=(codigo,), daemon=True).start()

    def escaneo_codigo(self, codigo):
        encontrado = False
        for nombre, tab in self.inventarios_tabs.items():
            res = tab.actualizar_codigo(codigo)
            if res:
                encontrado = True
        self.queue.put(("feedback", encontrado, codigo))
        if not encontrado:
            self.agregar_no_encontrado(codigo)
        logger.info(f"Escaneo → Código {codigo} {'ENCONTRADO' if encontrado else 'NO encontrado'}")

    def agregar_no_encontrado(self, codigo):
        codigo = normalizar_codigo(codigo)
        if codigo in self.no_encontrados_contador:
            self.no_encontrados_contador[codigo] += 1
            for item in self.tree_no_encontrados.get_children():
                vals = self.tree_no_encontrados.item(item, "values")
                if vals[0] == codigo:
                    self.tree_no_encontrados.item(item, values=(codigo, str(self.no_encontrados_contador[codigo])))
                    break
        else:
            self.no_encontrados_contador[codigo] = 1
            self.tree_no_encontrados.insert("", "end", values=(codigo, "1"), tags=("rojo",))

    def procesar_queue(self):
        try:
            while True:
                msg = self.queue.get_nowait()
                if isinstance(msg, tuple) and msg[0] == "feedback":
                    _, encontrado, codigo = msg
                    if encontrado:
                        self.mostrar_feedback(f"Código {codigo} escaneado correctamente.", "green")
                    else:
                        self.mostrar_feedback(f"Código {codigo} NO encontrado.", "red")
        except queue.Empty:
            pass
        self.after(100, self.procesar_queue)

    def mostrar_feedback(self, mensaje, color):
        self.lbl_feedback.configure(text=mensaje, text_color=color)
        self.after(3000, lambda: self.lbl_feedback.configure(text=""))

    def exportar_actual(self):
        try:
            current_tab = self.notebook.select()
            if not current_tab:
                messagebox.showwarning("Atención", "No hay pestaña seleccionada.")
                return
            tab_widget = self.nametowidget(current_tab)
            tab = None
            for nombre, t in self.inventarios_tabs.items():
                if t.frame == tab_widget:
                    tab = t
                    nombre_tab = nombre
                    break
            if tab is None:
                return

            path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                filetypes=[("Excel files", "*.xlsx")])
            if not path:
                return

            sobrantes = []
            faltantes = []
            for art in tab.inventario.articulos:
                codigo = art.codigo
                descripcion = art.descripcion
                base = art.cantidad
                escaneado = tab.escaner.encontrados.get(codigo, 0)
                faltante = max(base - escaneado, 0)
                sobrante = max(escaneado - base, 0)
                if sobrante > 0:
                    sobrantes.append({"Código": codigo, "Descripción": descripcion, "Cantidad": sobrante})
                if faltante > 0:
                    faltantes.append({"Código": codigo, "Descripción": descripcion, "Cantidad": faltante})

            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                df_empty = pd.DataFrame()
                df_empty.to_excel(writer, sheet_name=nombre_tab[:31], index=False)
                ws = writer.sheets[nombre_tab[:31]]

                if sobrantes:
                    df_sobrantes = pd.DataFrame(sobrantes)
                    ws.append(["SOBRANTES"])
                    for r in dataframe_to_rows(df_sobrantes, index=False, header=True):
                        ws.append(r)
                    start_faltantes_row = ws.max_row + 2
                else:
                    start_faltantes_row = 2

                if faltantes:
                    df_faltantes = pd.DataFrame(faltantes)
                    ws.cell(row=start_faltantes_row, column=1, value="FALTANTES")
                    for i, r in enumerate(dataframe_to_rows(df_faltantes, index=False, header=True), start=start_faltantes_row + 1):
                        for j, val in enumerate(r, start=1):
                            ws.cell(row=i, column=j, value=val)

            wb = openpyxl.load_workbook(path)

            rojo_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            amarillo_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")

            ws = wb[nombre_tab[:31]]

            for col in ws.columns:
                max_length = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                ws.column_dimensions[col_letter].width = max_length + 2

            for row in range(1, ws.max_row + 1):
                cell_val = ws.cell(row=row, column=1).value
                if cell_val == "SOBRANTES":
                    r = row + 1
                    while r <= ws.max_row:
                        first_cell = ws.cell(row=r, column=1).value
                        if first_cell in (None, "", "FALTANTES"):
                            break
                        for c in range(1, 4):
                            ws.cell(row=r, column=c).fill = amarillo_fill
                        r += 1

            for row in range(1, ws.max_row + 1):
                cell_val = ws.cell(row=row, column=1).value
                if cell_val == "FALTANTES":
                    r = row + 1
                    while r <= ws.max_row:
                        first_cell = ws.cell(row=r, column=1).value
                        if first_cell in (None, ""):
                            break
                        for c in range(1, 4):
                            ws.cell(row=r, column=c).fill = rojo_fill
                        r += 1

            wb.save(path)
            messagebox.showinfo("Exportar", f"Inventario '{nombre_tab}' exportado a {path}")
            logger.info(f"Inventario '{nombre_tab}' exportado a {path}")
        except Exception as e:
            logger.exception(f"Error exportando inventario actual: {e}")
            messagebox.showerror("Error", "No se pudo exportar el inventario. Revisa los logs.")

    def exportar_todos_manifiestos(self):
        try:
            if not self.inventarios_tabs:
                messagebox.showwarning("Atención", "No hay inventarios cargados para exportar.")
                return
            path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                filetypes=[("Excel files", "*.xlsx")])
            if not path:
                return

            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                for nombre, tab in self.inventarios_tabs.items():
                    sobrantes = []
                    faltantes = []
                    for art in tab.inventario.articulos:
                        codigo = art.codigo
                        descripcion = art.descripcion
                        base = art.cantidad
                        escaneado = tab.escaner.encontrados.get(codigo, 0)
                        faltante = max(base - escaneado, 0)
                        sobrante = max(escaneado - base, 0)
                        if sobrante > 0:
                            sobrantes.append({"Código": codigo, "Descripción": descripcion, "Cantidad": sobrante})
                        if faltante > 0:
                            faltantes.append({"Código": codigo, "Descripción": descripcion, "Cantidad": faltante})

                    df_empty = pd.DataFrame()
                    df_empty.to_excel(writer, sheet_name=nombre[:31], index=False)
                    ws = writer.sheets[nombre[:31]]

                    if sobrantes:
                        df_sobrantes = pd.DataFrame(sobrantes)
                        ws.append(["SOBRANTES"])
                        for r in dataframe_to_rows(df_sobrantes, index=False, header=True):
                            ws.append(r)
                        start_faltantes_row = ws.max_row + 2
                    else:
                        start_faltantes_row = 2

                    if faltantes:
                        df_faltantes = pd.DataFrame(faltantes)
                        ws.cell(row=start_faltantes_row, column=1, value="FALTANTES")
                        for i, r in enumerate(dataframe_to_rows(df_faltantes, index=False, header=True), start=start_faltantes_row + 1):
                            for j, val in enumerate(r, start=1):
                                ws.cell(row=i, column=j, value=val)

                no_encontrados_data = []
                for codigo, cantidad in self.no_encontrados_contador.items():
                    no_encontrados_data.append({"Código": codigo, "Cantidad": cantidad})
                df_no = pd.DataFrame(no_encontrados_data)
                df_no.to_excel(writer, sheet_name="No Encontrados", index=False)

            wb = openpyxl.load_workbook(path)

            rojo_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            amarillo_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")

            for sheetname in wb.sheetnames:
                ws = wb[sheetname]

                for col in ws.columns:
                    max_length = 0
                    col_letter = get_column_letter(col[0].column)
                    for cell in col:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                    ws.column_dimensions[col_letter].width = max_length + 2

                if sheetname != "No Encontrados":
                    for row in range(1, ws.max_row + 1):
                        cell_val = ws.cell(row=row, column=1).value
                        if cell_val == "SOBRANTES":
                            r = row + 1
                            while r <= ws.max_row:
                                first_cell = ws.cell(row=r, column=1).value
                                if first_cell in (None, "", "FALTANTES"):
                                    break
                                for c in range(1, 4):
                                    ws.cell(row=r, column=c).fill = amarillo_fill
                                r += 1

                    for row in range(1, ws.max_row + 1):
                        cell_val = ws.cell(row=row, column=1).value
                        if cell_val == "FALTANTES":
                            r = row + 1
                            while r <= ws.max_row:
                                first_cell = ws.cell(row=r, column=1).value
                                if first_cell in (None, ""):
                                    break
                                for c in range(1, 4):
                                    ws.cell(row=r, column=c).fill = rojo_fill
                                r += 1

            wb.save(path)
            messagebox.showinfo("Exportar", f"Todos los manifiestos exportados a {path}")
            logger.info(f"Todos los manifiestos exportados a {path}")
        except Exception as e:
            logger.exception(f"Error exportando todos los manifiestos: {e}")
            messagebox.showerror("Error", "No se pudieron exportar todos los manifiestos. Revisa los logs.")

    def match_todo(self):
        try:
            current_tab = self.notebook.select()
            if not current_tab:
                messagebox.showwarning("Atención", "No hay pestaña seleccionada.")
                return
            tab_widget = self.nametowidget(current_tab)
            tab = None
            for t in self.inventarios_tabs.values():
                if t.frame == tab_widget:
                    tab = t
                    break
            if tab is None:
                return

            for art in tab.inventario.articulos:
                codigo = art.codigo
                cantidad_base = art.cantidad
                tab.escaner.encontrados[codigo] = cantidad_base
            tab.cargar_datos()
            for item in tab.tree.get_children():
                vals = tab.tree.item(item, "values")
                codigo = vals[0]
                base = int(vals[2])
                escaneado = tab.escaner.encontrados.get(codigo, 0)
                tag = tab._definir_color(base, escaneado)
                tab.tree.item(item, values=(vals[0], vals[1], base, escaneado), tags=(tag,))
            logger.info("Match Todo ejecutado correctamente")
        except Exception as e:
            logger.exception(f"Error en Match Todo: {e}")
            messagebox.showerror("Error", "Error ejecutando Match Todo. Revisa los logs.")

    def incrementar_cantidad(self):
        tree, item = self._obtener_treeview_y_item_seleccionado()
        if not tree or not item:
            return
        vals = list(tree.item(item, "values"))
        if tree == self.tree_no_encontrados:
            try:
                cantidad = int(vals[1])
            except:
                return
            cantidad += 1
            vals[1] = str(cantidad)
            tree.item(item, values=vals)
            self._actualizar_contador(tree, vals[0], cantidad)
        else:
            try:
                cantidad = int(vals[3])
            except:
                return
            cantidad += 1
            vals[3] = str(cantidad)
            tree.item(item, values=vals)
            self._actualizar_contador(tree, vals[0], cantidad)

    def decrementar_cantidad(self):
        tree, item = self._obtener_treeview_y_item_seleccionado()
        if not tree or not item:
            return
        vals = list(tree.item(item, "values"))
        if tree == self.tree_no_encontrados:
            try:
                cantidad = int(vals[1])
            except:
                return
            if cantidad <= 0:
                return
            cantidad -= 1
            vals[1] = str(cantidad)
            tree.item(item, values=vals)
            self._actualizar_contador(tree, vals[0], cantidad)
        else:
            try:
                cantidad = int(vals[3])
            except:
                return
            if cantidad <= 0:
                return
            cantidad -= 1
            vals[3] = str(cantidad)
            tree.item(item, values=vals)
            self._actualizar_contador(tree, vals[0], cantidad)

    def _obtener_treeview_y_item_seleccionado(self):
        current_tab = self.notebook.select()
        if current_tab:
            tab_widget = self.nametowidget(current_tab)
            for tab in self.inventarios_tabs.values():
                if tab.frame == tab_widget:
                    sel = tab.tree.selection()
                    if sel:
                        return tab.tree, sel[0]
                    break
        sel_no = self.tree_no_encontrados.selection()
        if sel_no:
            return self.tree_no_encontrados, sel_no[0]
        return None, None

    def _actualizar_contador(self, tree, codigo, cantidad):
        if tree == self.tree_no_encontrados:
            self.no_encontrados_contador[codigo] = cantidad
            if cantidad == 0:
                for item in tree.get_children():
                    vals = tree.item(item, "values")
                    if vals[0] == codigo:
                        tree.delete(item)
                        del self.no_encontrados_contador[codigo]
                        break
        else:
            current_tab = self.notebook.select()
            if not current_tab:
                return
            tab_widget = self.nametowidget(current_tab)
            for tab in self.inventarios_tabs.values():
                if tab.frame == tab_widget:
                    tab.escaner.encontrados[codigo] = cantidad
                    for item in tab.tree.get_children():
                        vals = tab.tree.item(item, "values")
                        if vals[0] == codigo:
                            base = int(vals[2])
                            tag = tab._definir_color(base, cantidad)
                            tab.tree.item(item, tags=(tag,))
                            break
                    break

    def copiar_codigo(self, event=None):
        tree, item = self._obtener_treeview_y_item_seleccionado()
        if not tree or not item:
            return
        vals = tree.item(item, "values")
        if not vals:
            return
        codigo = vals[0]
        self.clipboard_clear()
        self.clipboard_append(str(codigo))
        self.mostrar_feedback(f"Código {codigo} copiado al portapapeles.", "white")

    def on_closing(self):
        logger.info("Cierre de aplicación solicitado")
        if messagebox.askyesno("Confirmar cierre",
                               "Si cierra la aplicación, podría perder toda la información no exportada.\n¿Desea salir?"):
            self.hacer_backup()
            logger.info("Aplicación cerrada correctamente ✅")
            self.destroy()

    def hacer_backup(self):
        try:
            data = {
                "inventarios": {},
                "no_encontrados": self.no_encontrados_contador
            }
            for nombre, tab in self.inventarios_tabs.items():
                inventario_data = []
                for item in tab.tree.get_children():
                    vals = tab.tree.item(item, "values")
                    inventario_data.append({
                        "codigo": vals[0],
                        "descripcion": vals[1],
                        "base": vals[2],
                        "escaneado": vals[3]
                    })
                data["inventarios"][nombre] = inventario_data
            with open(BACKUP_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            logger.info("Backup guardado correctamente")
        except Exception as e:
            logger.exception(f"Error guardando backup: {e}")

    def intentar_cargar_backup(self):
        if not os.path.exists(BACKUP_FILE):
            return
        if messagebox.askyesno("Restaurar sesión",
                               "Se encontró una sesión anterior. ¿Desea restaurarla?"):
            try:
                with open(BACKUP_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.no_encontrados_contador = data.get("no_encontrados", {})
                for tab in list(self.inventarios_tabs.values()):
                    self.notebook.forget(tab.frame)
                self.inventarios_tabs.clear()
                for nombre, inventario_data in data.get("inventarios", {}).items():
                    inventario = self._crear_inventario_desde_backup(inventario_data, nombre)
                    tab = InventarioTab(self.notebook, inventario)
                    self.inventarios_tabs[nombre] = tab
                    self.notebook.add(tab.frame, text=nombre)
                    for item in tab.tree.get_children():
                        vals = tab.tree.item(item, "values")
                        codigo = vals[0]
                        escaneado = 0
                        for art in inventario_data:
                            if art["codigo"] == codigo:
                                escaneado = int(art.get("escaneado", 0))
                                break
                        base = int(vals[2])
                        tag = tab._definir_color(base, escaneado)
                        tab.tree.item(item, values=(vals[0], vals[1], base, escaneado), tags=(tag,))
                        tab.escaner.encontrados[codigo] = escaneado
                self.tree_no_encontrados.delete(*self.tree_no_encontrados.get_children())
                for codigo, cantidad in self.no_encontrados_contador.items():
                    self.tree_no_encontrados.insert("", "end", values=(codigo, str(cantidad)), tags=("rojo",))
                logger.info("Sesión restaurada correctamente")
            except Exception as e:
                logger.exception(f"No se pudo restaurar la sesión: {e}")
                messagebox.showerror("Error", f"No se pudo restaurar la sesión: {e}")

    def _crear_inventario_desde_backup(self, inventario_data, nombre):
        class Articulo:
            def __init__(self, codigo, descripcion, cantidad):
                self.codigo = codigo
                self.descripcion = descripcion
                self.cantidad = cantidad

        class InventarioSimulado:
            def __init__(self, nombre, articulos):
                self.nombre = nombre
                self.articulos = articulos

        articulos = []
        for art in inventario_data:
            articulos.append(Articulo(art["codigo"], art["descripcion"], int(art["base"])))
        return InventarioSimulado(nombre, articulos)


if __name__ == "__main__":
    try:
        app = App()
        app.mainloop()
    except Exception as e:
        logger.exception(f"Error crítico al iniciar la aplicación: {e}")