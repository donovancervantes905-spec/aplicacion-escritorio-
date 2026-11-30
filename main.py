import tkinter as tk
from tkinter import ttk, messagebox
import database as db

class BibliotecaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Biblioteca - Tkinter + SQLite")
        self.root.geometry("1100x700")
        self.root.minsize(950, 600)
        
        # Inicializar base de datos
        db.init_db()

        self.usuario_actual = None
        self.configurar_estilos()
        self.mostrar_login()

    def configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Paleta de colores sobria y profesional
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TNotebook.Tab", padding=[15, 6], font=("Segoe UI", 10, "bold"))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e1e1e1")
        style.configure("Treeview", rowheight=26)
        style.map("Treeview", background=[('selected', '#0078d7')])
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), foreground="white", background="#0078d7")

    # ==========================
    # PANTALLA DE AUTENTICACIÓN
    # ==========================
    def mostrar_login(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        login_frame = ttk.Frame(self.root, padding=30)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(login_frame, text="Sistema de Biblioteca", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 5))
        ttk.Label(login_frame, text="Inicio de Sesión", font=("Segoe UI", 12), foreground="gray").grid(row=1, column=0, columnspan=2, pady=(0, 20))

        ttk.Label(login_frame, text="Usuario:").grid(row=2, column=0, sticky="w", pady=5)
        self.ent_user = ttk.Entry(login_frame, width=28)
        self.ent_user.grid(row=2, column=1, pady=5)
        self.ent_user.insert(0, "admin")

        ttk.Label(login_frame, text="Contraseña:").grid(row=3, column=0, sticky="w", pady=5)
        self.ent_pass = ttk.Entry(login_frame, width=28, show="•")
        self.ent_pass.grid(row=3, column=1, pady=5)
        self.ent_pass.insert(0, "admin123")
        self.ent_pass.bind("<Return>", lambda e: self.procesar_login())

        btn_ingresar = ttk.Button(login_frame, text="Ingresar", style="Accent.TButton", command=self.procesar_login)
        btn_ingresar.grid(row=4, column=0, columnspan=2, pady=(20, 10), sticky="we")

        ttk.Label(login_frame, text="* Credenciales iniciales: admin / admin123", font=("Segoe UI", 8), foreground="#777").grid(row=5, column=0, columnspan=2)

    def procesar_login(self):
        user = self.ent_user.get().strip()
        pwd = self.ent_pass.get().strip()
        if not user or not pwd:
            messagebox.showwarning("Atención", "Por favor ingresa usuario y contraseña.")
            return

        usuario = db.verificar_login(user, pwd)
        if usuario:
            self.usuario_actual = usuario
            self.mostrar_interfaz_principal()
        else:
            messagebox.showerror("Error", "Credenciales incorrectas o usuario inactivo.")

    # ==========================
    # INTERFAZ PRINCIPAL
    # ==========================
    def mostrar_interfaz_principal(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        # Barra superior con info de usuario
        top_bar = ttk.Frame(self.root, padding=10)
        top_bar.pack(fill="x")

        ttk.Label(top_bar, text="📚 Sistema de Biblioteca Escolar / Universitaria", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Button(top_bar, text="Cerrar Sesión", command=self.mostrar_login).pack(side="right", padx=5)
        ttk.Label(top_bar, text=f"👤 Usuario: {self.usuario_actual['username']} ({self.usuario_actual['rol']}) | ", font=("Segoe UI", 10)).pack(side="right")

        # Pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        self.tab_libros = ttk.Frame(self.notebook, padding=10)
        self.tab_lectores = ttk.Frame(self.notebook, padding=10)
        self.tab_prestamos = ttk.Frame(self.notebook, padding=10)
        self.tab_reportes = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.tab_libros, text="📖 Libros")
        self.notebook.add(self.tab_lectores, text="👥 Lectores")
        self.notebook.add(self.tab_prestamos, text="🔄 Préstamos y Devoluciones")
        self.notebook.add(self.tab_reportes, text="⚠️ Reporte de Atrasos")

        self.construir_tab_libros()
        self.construir_tab_lectores()
        self.construir_tab_prestamos()
        self.construir_tab_reportes()

    # --------------------------
    # 1. MÓDULO LIBROS
    # --------------------------
    def construir_tab_libros(self):
        frame_form = ttk.LabelFrame(self.tab_libros, text="Gestión de Libro", padding=10)
        frame_form.pack(side="left", fill="y", padx=(0, 10))

        self.libro_id_sel = None

        ttk.Label(frame_form, text="ISBN:").grid(row=0, column=0, sticky="w", pady=4)
        self.txt_libro_isbn = ttk.Entry(frame_form, width=22)
        self.txt_libro_isbn.grid(row=0, column=1, pady=4)

        ttk.Label(frame_form, text="Título:").grid(row=1, column=0, sticky="w", pady=4)
        self.txt_libro_titulo = ttk.Entry(frame_form, width=22)
        self.txt_libro_titulo.grid(row=1, column=1, pady=4)

        ttk.Label(frame_form, text="Autor:").grid(row=2, column=0, sticky="w", pady=4)
        self.txt_libro_autor = ttk.Entry(frame_form, width=22)
        self.txt_libro_autor.grid(row=2, column=1, pady=4)

        ttk.Label(frame_form, text="Categoría:").grid(row=3, column=0, sticky="w", pady=4)
        self.txt_libro_cat = ttk.Entry(frame_form, width=22)
        self.txt_libro_cat.grid(row=3, column=1, pady=4)

        ttk.Label(frame_form, text="Año:").grid(row=4, column=0, sticky="w", pady=4)
        self.txt_libro_anio = ttk.Entry(frame_form, width=22)
        self.txt_libro_anio.grid(row=4, column=1, pady=4)

        ttk.Label(frame_form, text="Stock Total:").grid(row=5, column=0, sticky="w", pady=4)
        self.txt_libro_stock = ttk.Entry(frame_form, width=22)
        self.txt_libro_stock.grid(row=5, column=1, pady=4)

        btn_box = ttk.Frame(frame_form)
        btn_box.grid(row=6, column=0, columnspan=2, pady=15, sticky="we")

        ttk.Button(btn_box, text="Guardar / Actualizar", command=self.guardar_libro).pack(fill="x", pady=2)
        ttk.Button(btn_box, text="Limpiar Formulario", command=self.limpiar_form_libro).pack(fill="x", pady=2)
        ttk.Button(btn_box, text="Eliminar / Desactivar", command=self.eliminar_libro).pack(fill="x", pady=2)
        ttk.Button(btn_box, text="Alternar Activo/Inactivo", command=self.toggle_activo_libro).pack(fill="x", pady=2)

        # Tabla de libros
        frame_tabla = ttk.Frame(self.tab_libros)
        frame_tabla.pack(side="right", fill="both", expand=True)

        # Buscador
        search_box = ttk.Frame(frame_tabla)
        search_box.pack(fill="x", pady=(0, 5))
        ttk.Label(search_box, text="Buscar:").pack(side="left")
        self.txt_buscar_libro = ttk.Entry(search_box)
        self.txt_buscar_libro.pack(side="left", fill="x", expand=True, padx=5)
        self.txt_buscar_libro.bind("<KeyRelease>", lambda e: self.cargar_libros())

        columnas = ("id", "isbn", "titulo", "autor", "cat", "anio", "total", "disp", "activo")
        self.tree_libros = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")
        self.tree_libros.heading("id", text="ID")
        self.tree_libros.heading("isbn", text="ISBN")
        self.tree_libros.heading("titulo", text="Título")
        self.tree_libros.heading("autor", text="Autor")
        self.tree_libros.heading("cat", text="Categoría")
        self.tree_libros.heading("anio", text="Año")
        self.tree_libros.heading("total", text="Stock Total")
        self.tree_libros.heading("disp", text="Stock Disp.")
        self.tree_libros.heading("activo", text="Estado")

        self.tree_libros.column("id", width=35, anchor="center")
        self.tree_libros.column("isbn", width=95)
        self.tree_libros.column("titulo", width=180)
        self.tree_libros.column("autor", width=130)
        self.tree_libros.column("cat", width=90)
        self.tree_libros.column("anio", width=50, anchor="center")
        self.tree_libros.column("total", width=75, anchor="center")
        self.tree_libros.column("disp", width=75, anchor="center")
        self.tree_libros.column("activo", width=70, anchor="center")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree_libros.yview)
        self.tree_libros.configure(yscrollcommand=scroll_y.set)
        scroll_y.pack(side="right", fill="y")
        self.tree_libros.pack(fill="both", expand=True)
        self.tree_libros.bind("<<TreeviewSelect>>", self.seleccionar_libro)

        self.cargar_libros()

    def cargar_libros(self):
        for row in self.tree_libros.get_children():
            self.tree_libros.delete(row)
        filtro = self.txt_buscar_libro.get().strip() if hasattr(self, 'txt_buscar_libro') else ""
        for l in db.listar_libros(filtro):
            estado_txt = "Activo" if l[8] == 1 else "Inactivo"
            self.tree_libros.insert("", "end", values=(l[0], l[1], l[2], l[3], l[4], l[5], l[6], l[7], estado_txt))

    def seleccionar_libro(self, event):
        sel = self.tree_libros.selection()
        if sel:
            item = self.tree_libros.item(sel[0])['values']
            self.libro_id_sel = item[0]
            self.txt_libro_isbn.delete(0, "end"); self.txt_libro_isbn.insert(0, item[1])
            self.txt_libro_titulo.delete(0, "end"); self.txt_libro_titulo.insert(0, item[2])
            self.txt_libro_autor.delete(0, "end"); self.txt_libro_autor.insert(0, item[3])
            self.txt_libro_cat.delete(0, "end"); self.txt_libro_cat.insert(0, item[4])
            self.txt_libro_anio.delete(0, "end"); self.txt_libro_anio.insert(0, item[5])
            self.txt_libro_stock.delete(0, "end"); self.txt_libro_stock.insert(0, item[6])

    def limpiar_form_libro(self):
        self.libro_id_sel = None
        self.txt_libro_isbn.delete(0, "end")
        self.txt_libro_titulo.delete(0, "end")
        self.txt_libro_autor.delete(0, "end")
        self.txt_libro_cat.delete(0, "end")
        self.txt_libro_anio.delete(0, "end")
        self.txt_libro_stock.delete(0, "end")
        if self.tree_libros.selection():
            self.tree_libros.selection_remove(self.tree_libros.selection())

    def guardar_libro(self):
        isbn = self.txt_libro_isbn.get().strip()
        titulo = self.txt_libro_titulo.get().strip()
        autor = self.txt_libro_autor.get().strip()
        cat = self.txt_libro_cat.get().strip()
        anio = self.txt_libro_anio.get().strip()
        stock = self.txt_libro_stock.get().strip()

        if not (isbn and titulo and autor and cat and anio and stock):
            messagebox.showwarning("Campos Requeridos", "Por favor completa todos los campos del libro.")
            return

        try:
            int(anio)
            stock_int = int(stock)
            if stock_int < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Año y Stock deben ser números enteros válidos y positivos.")
            return

        if self.libro_id_sel:
            ok, msg = db.actualizar_libro(self.libro_id_sel, isbn, titulo, autor, cat, anio, stock)
        else:
            ok, msg = db.registrar_libro(isbn, titulo, autor, cat, anio, stock)

        if ok:
            messagebox.showinfo("Éxito", msg)
            self.limpiar_form_libro()
            self.cargar_libros()
            self.actualizar_combos_prestamos()
        else:
            messagebox.showerror("Aviso", msg)

    def eliminar_libro(self):
        if not self.libro_id_sel:
            messagebox.showwarning("Atención", "Selecciona un libro de la tabla primero.")
            return
        
        # Cumple la regla: no borrar libro con préstamo activo; desactivar
        ok, msg = db.eliminar_o_desactivar_libro(self.libro_id_sel)
        if ok:
            messagebox.showinfo("Resultado", msg)
        else:
            messagebox.showwarning("Regla de Negocio", msg)
        self.limpiar_form_libro()
        self.cargar_libros()
        self.actualizar_combos_prestamos()

    def toggle_activo_libro(self):
        if not self.libro_id_sel:
            messagebox.showwarning("Atención", "Selecciona un libro de la tabla.")
            return
        item = self.tree_libros.item(self.tree_libros.selection()[0])['values']
        nuevo_val = 0 if item[8] == "Activo" else 1
        db.toggle_activo_libro(self.libro_id_sel, nuevo_val)
        self.cargar_libros()
        self.actualizar_combos_prestamos()

    # --------------------------
    # 2. MÓDULO LECTORES
    # --------------------------
    def construir_tab_lectores(self):
        frame_form = ttk.LabelFrame(self.tab_lectores, text="Gestión de Lector", padding=10)
        frame_form.pack(side="left", fill="y", padx=(0, 10))

        self.lector_id_sel = None

        ttk.Label(frame_form, text="Folio:").grid(row=0, column=0, sticky="w", pady=4)
        self.txt_lector_folio = ttk.Entry(frame_form, width=22)
        self.txt_lector_folio.grid(row=0, column=1, pady=4)

        ttk.Label(frame_form, text="Nombre:").grid(row=1, column=0, sticky="w", pady=4)
        self.txt_lector_nombre = ttk.Entry(frame_form, width=22)
        self.txt_lector_nombre.grid(row=1, column=1, pady=4)

        ttk.Label(frame_form, text="Correo:").grid(row=2, column=0, sticky="w", pady=4)
        self.txt_lector_correo = ttk.Entry(frame_form, width=22)
        self.txt_lector_correo.grid(row=2, column=1, pady=4)

        ttk.Label(frame_form, text="Teléfono:").grid(row=3, column=0, sticky="w", pady=4)
        self.txt_lector_tel = ttk.Entry(frame_form, width=22)
        self.txt_lector_tel.grid(row=3, column=1, pady=4)

        ttk.Label(frame_form, text="Tipo:").grid(row=4, column=0, sticky="w", pady=4)
        self.cmb_lector_tipo = ttk.Combobox(frame_form, values=["alumno", "docente", "externo"], state="readonly", width=20)
        self.cmb_lector_tipo.set("alumno")
        self.cmb_lector_tipo.grid(row=4, column=1, pady=4)

        btn_box = ttk.Frame(frame_form)
        btn_box.grid(row=5, column=0, columnspan=2, pady=15, sticky="we")

        ttk.Button(btn_box, text="Guardar / Actualizar", command=self.guardar_lector).pack(fill="x", pady=2)
        ttk.Button(btn_box, text="Limpiar Formulario", command=self.limpiar_form_lector).pack(fill="x", pady=2)
        ttk.Button(btn_box, text="Eliminar / Desactivar", command=self.eliminar_lector).pack(fill="x", pady=2)
        ttk.Button(btn_box, text="Alternar Activo/Inactivo", command=self.toggle_activo_lector).pack(fill="x", pady=2)

        # Tabla de lectores
        frame_tabla = ttk.Frame(self.tab_lectores)
        frame_tabla.pack(side="right", fill="both", expand=True)

        search_box = ttk.Frame(frame_tabla)
        search_box.pack(fill="x", pady=(0, 5))
        ttk.Label(search_box, text="Buscar:").pack(side="left")
        self.txt_buscar_lector = ttk.Entry(search_box)
        self.txt_buscar_lector.pack(side="left", fill="x", expand=True, padx=5)
        self.txt_buscar_lector.bind("<KeyRelease>", lambda e: self.cargar_lectores())

        columnas = ("id", "folio", "nombre", "correo", "tel", "tipo", "activo")
        self.tree_lectores = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")
        self.tree_lectores.heading("id", text="ID")
        self.tree_lectores.heading("folio", text="Folio")
        self.tree_lectores.heading("nombre", text="Nombre Completo")
        self.tree_lectores.heading("correo", text="Correo Electrónico")
        self.tree_lectores.heading("tel", text="Teléfono")
        self.tree_lectores.heading("tipo", text="Tipo")
        self.tree_lectores.heading("activo", text="Estado")

        self.tree_lectores.column("id", width=35, anchor="center")
        self.tree_lectores.column("folio", width=90)
        self.tree_lectores.column("nombre", width=170)
        self.tree_lectores.column("correo", width=170)
        self.tree_lectores.column("tel", width=95)
        self.tree_lectores.column("tipo", width=80, anchor="center")
        self.tree_lectores.column("activo", width=70, anchor="center")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree_lectores.yview)
        self.tree_lectores.configure(yscrollcommand=scroll_y.set)
        scroll_y.pack(side="right", fill="y")
        self.tree_lectores.pack(fill="both", expand=True)
        self.tree_lectores.bind("<<TreeviewSelect>>", self.seleccionar_lector)

        self.cargar_lectores()

    def cargar_lectores(self):
        for row in self.tree_lectores.get_children():
            self.tree_lectores.delete(row)
        filtro = self.txt_buscar_lector.get().strip() if hasattr(self, 'txt_buscar_lector') else ""
        for lec in db.listar_lectores(filtro):
            estado_txt = "Activo" if lec[6] == 1 else "Inactivo"
            self.tree_lectores.insert("", "end", values=(lec[0], lec[1], lec[2], lec[3], lec[4], lec[5], estado_txt))

    def seleccionar_lector(self, event):
        sel = self.tree_lectores.selection()
        if sel:
            item = self.tree_lectores.item(sel[0])['values']
            self.lector_id_sel = item[0]
            self.txt_lector_folio.delete(0, "end"); self.txt_lector_folio.insert(0, item[1])
            self.txt_lector_nombre.delete(0, "end"); self.txt_lector_nombre.insert(0, item[2])
            self.txt_lector_correo.delete(0, "end"); self.txt_lector_correo.insert(0, item[3])
            self.txt_lector_tel.delete(0, "end"); self.txt_lector_tel.insert(0, item[4])
            self.cmb_lector_tipo.set(item[5])

    def limpiar_form_lector(self):
        self.lector_id_sel = None
        self.txt_lector_folio.delete(0, "end")
        self.txt_lector_nombre.delete(0, "end")
        self.txt_lector_correo.delete(0, "end")
        self.txt_lector_tel.delete(0, "end")
        self.cmb_lector_tipo.set("alumno")
        if self.tree_lectores.selection():
            self.tree_lectores.selection_remove(self.tree_lectores.selection())

    def guardar_lector(self):
        folio = self.txt_lector_folio.get().strip()
        nombre = self.txt_lector_nombre.get().strip()
        correo = self.txt_lector_correo.get().strip()
        tel = self.txt_lector_tel.get().strip()
        tipo = self.cmb_lector_tipo.get().strip()

        if not (folio and nombre and correo and tel and tipo):
            messagebox.showwarning("Campos Requeridos", "Por favor completa todos los campos del lector.")
            return

        if self.lector_id_sel:
            ok, msg = db.actualizar_lector(self.lector_id_sel, folio, nombre, correo, tel, tipo)
        else:
            ok, msg = db.registrar_lector(folio, nombre, correo, tel, tipo)

        if ok:
            messagebox.showinfo("Éxito", msg)
            self.limpiar_form_lector()
            self.cargar_lectores()
            self.actualizar_combos_prestamos()
        else:
            messagebox.showerror("Aviso", msg)

    def eliminar_lector(self):
        if not self.lector_id_sel:
            messagebox.showwarning("Atención", "Selecciona un lector de la tabla primero.")
            return

        # Cumple regla: No borrar lector con préstamo activo; desactivar
        ok, msg = db.eliminar_o_desactivar_lector(self.lector_id_sel)
        if ok:
            messagebox.showinfo("Resultado", msg)
        else:
            messagebox.showwarning("Regla de Negocio", msg)
        self.limpiar_form_lector()
        self.cargar_lectores()
        self.actualizar_combos_prestamos()

    def toggle_activo_lector(self):
        if not self.lector_id_sel:
            messagebox.showwarning("Atención", "Selecciona un lector de la tabla.")
            return
        item = self.tree_lectores.item(self.tree_lectores.selection()[0])['values']
        nuevo_val = 0 if item[6] == "Activo" else 1
        db.toggle_activo_lector(self.lector_id_sel, nuevo_val)
        self.cargar_lectores()
        self.actualizar_combos_prestamos()

    # --------------------------
    # 3. MÓDULO PRÉSTAMOS & DEVOLUCIONES (JOIN OBLIGATORIO)
    # --------------------------
    def construir_tab_prestamos(self):
        frame_nuevo = ttk.LabelFrame(self.tab_prestamos, text="Registrar Nuevo Préstamo (Vence en 7 días, descuenta 1 stock)", padding=10)
        frame_nuevo.pack(fill="x", pady=(0, 10))

        ttk.Label(frame_nuevo, text="Lector Activo:").grid(row=0, column=0, sticky="w", padx=5)
        self.cmb_prestamo_lector = ttk.Combobox(frame_nuevo, state="readonly", width=40)
        self.cmb_prestamo_lector.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_nuevo, text="Libro con Stock:").grid(row=0, column=2, sticky="w", padx=5)
        self.cmb_prestamo_libro = ttk.Combobox(frame_nuevo, state="readonly", width=45)
        self.cmb_prestamo_libro.grid(row=0, column=3, padx=5, pady=5)

        btn_prestar = ttk.Button(frame_nuevo, text="➕ Realizar Préstamo", style="Accent.TButton", command=self.ejecutar_prestamo)
        btn_prestar.grid(row=0, column=4, padx=10, pady=5)

        # Acciones de la tabla y filtro
        frame_acciones = ttk.Frame(self.tab_prestamos)
        frame_acciones.pack(fill="x", pady=5)

        self.btn_devolver = ttk.Button(frame_acciones, text="📥 Registrar Devolución de Seleccionado", command=self.ejecutar_devolucion)
        self.btn_devolver.pack(side="left")

        self.chk_solo_activos_var = tk.BooleanVar(value=False)
        chk_activos = ttk.Checkbutton(frame_acciones, text="Ver sólo préstamos activos", variable=self.chk_solo_activos_var, command=self.cargar_prestamos)
        chk_activos.pack(side="right")

        # Tabla de préstamos con JOIN OBLIGATORIO
        frame_tabla = ttk.Frame(self.tab_prestamos)
        frame_tabla.pack(fill="both", expand=True)

        columnas = ("id", "lector", "folio", "libro", "isbn", "f_prestamo", "f_vence", "f_dev", "estado")
        self.tree_prestamos = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")
        self.tree_prestamos.heading("id", text="ID")
        self.tree_prestamos.heading("lector", text="Lector")
        self.tree_prestamos.heading("folio", text="Folio")
        self.tree_prestamos.heading("libro", text="Título del Libro")
        self.tree_prestamos.heading("isbn", text="ISBN")
        self.tree_prestamos.heading("f_prestamo", text="F. Préstamo")
        self.tree_prestamos.heading("f_vence", text="F. Vencimiento")
        self.tree_prestamos.heading("f_dev", text="F. Devolución")
        self.tree_prestamos.heading("estado", text="Estado")

        self.tree_prestamos.column("id", width=35, anchor="center")
        self.tree_prestamos.column("lector", width=150)
        self.tree_prestamos.column("folio", width=80)
        self.tree_prestamos.column("libro", width=220)
        self.tree_prestamos.column("isbn", width=95)
        self.tree_prestamos.column("f_prestamo", width=90, anchor="center")
        self.tree_prestamos.column("f_vence", width=90, anchor="center")
        self.tree_prestamos.column("f_dev", width=90, anchor="center")
        self.tree_prestamos.column("estado", width=70, anchor="center")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree_prestamos.yview)
        self.tree_prestamos.configure(yscrollcommand=scroll_y.set)
        scroll_y.pack(side="right", fill="y")
        self.tree_prestamos.pack(fill="both", expand=True)

        self.actualizar_combos_prestamos()
        self.cargar_prestamos()

    def actualizar_combos_prestamos(self):
        # Lectores activos
        lectores = [l for l in db.listar_lectores() if l[6] == 1]
        self.map_lectores = {f"{l[1]} - {l[2]}": l[0] for l in lectores}
        self.cmb_prestamo_lector['values'] = list(self.map_lectores.keys())
        if self.map_lectores:
            self.cmb_prestamo_lector.current(0)
        else:
            self.cmb_prestamo_lector.set('')

        # Libros activos con stock disponible > 0
        libros = [b for b in db.listar_libros() if b[8] == 1 and b[7] > 0]
        self.map_libros = {f"{b[1]} - {b[2]} (Disp: {b[7]})": b[0] for b in libros}
        self.cmb_prestamo_libro['values'] = list(self.map_libros.keys())
        if self.map_libros:
            self.cmb_prestamo_libro.current(0)
        else:
            self.cmb_prestamo_libro.set('')

    def ejecutar_prestamo(self):
        lector_txt = self.cmb_prestamo_lector.get()
        libro_txt = self.cmb_prestamo_libro.get()

        if not lector_txt or not libro_txt:
            messagebox.showwarning("Atención", "Selecciona un lector activo y un libro con stock.")
            return

        lector_id = self.map_lectores.get(lector_txt)
        libro_id = self.map_libros.get(libro_txt)

        # Reglas evaluadas dentro de database.registrar_prestamo
        ok, msg = db.registrar_prestamo(lector_id, libro_id)
        if ok:
            messagebox.showinfo("Préstamo Exitoso", msg)
            self.cargar_prestamos()
            self.cargar_libros()
            self.actualizar_combos_prestamos()
            self.cargar_reporte_atrasos()
        else:
            messagebox.showerror("Regla de Préstamo Violada", msg)

    def ejecutar_devolucion(self):
        sel = self.tree_prestamos.selection()
        if not sel:
            messagebox.showwarning("Atención", "Selecciona un préstamo de la lista para registrar la devolución.")
            return

        item = self.tree_prestamos.item(sel[0])['values']
        prestamo_id = item[0]
        estado = item[8]

        if estado == "devuelto":
            messagebox.showinfo("Información", "Este préstamo ya se encuentra devuelto.")
            return

        ok, msg = db.registrar_devolucion(prestamo_id)
        if ok:
            messagebox.showinfo("Devolución Exitosa", msg)
            self.cargar_prestamos()
            self.cargar_libros()
            self.actualizar_combos_prestamos()
            self.cargar_reporte_atrasos()
        else:
            messagebox.showerror("Error", msg)

    def cargar_prestamos(self):
        for row in self.tree_prestamos.get_children():
            self.tree_prestamos.delete(row)
        solo_activos = self.chk_solo_activos_var.get()
        # JOIN OBLIGATORIO: préstamo + nombre del lector + título del libro
        filas = db.listar_prestamos(solo_activos)
        for p in filas:
            self.tree_prestamos.insert("", "end", values=(p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8]))

    # --------------------------
    # 4. MÓDULO REPORTE DE ATRASOS (JOIN OBLIGATORIO)
    # --------------------------
    def construir_tab_reportes(self):
        top_reporte = ttk.Frame(self.tab_reportes)
        top_reporte.pack(fill="x", pady=(0, 10))

        ttk.Label(top_reporte, text="⚠️ Préstamos Activos con Fecha de Vencimiento Excedida (< Hoy)", 
                  font=("Segoe UI", 11, "bold"), foreground="#c0392b").pack(side="left")
        ttk.Button(top_reporte, text="🔄 Actualizar Reporte", command=self.cargar_reporte_atrasos).pack(side="right")

        frame_tabla = ttk.Frame(self.tab_reportes)
        frame_tabla.pack(fill="both", expand=True)

        columnas = ("id", "lector", "correo", "tel", "libro", "f_prestamo", "f_vence", "dias_atraso")
        self.tree_atrasos = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")
        self.tree_atrasos.heading("id", text="ID Préstamo")
        self.tree_atrasos.heading("lector", text="Lector")
        self.tree_atrasos.heading("correo", text="Correo Electrónico")
        self.tree_atrasos.heading("tel", text="Teléfono")
        self.tree_atrasos.heading("libro", text="Libro Prestado")
        self.tree_atrasos.heading("f_prestamo", text="F. Préstamo")
        self.tree_atrasos.heading("f_vence", text="F. Vencimiento")
        self.tree_atrasos.heading("dias_atraso", text="Días de Atraso")

        self.tree_atrasos.column("id", width=40, anchor="center")
        self.tree_atrasos.column("lector", width=150)
        self.tree_atrasos.column("correo", width=160)
        self.tree_atrasos.column("tel", width=95)
        self.tree_atrasos.column("libro", width=220)
        self.tree_atrasos.column("f_prestamo", width=90, anchor="center")
        self.tree_atrasos.column("f_vence", width=90, anchor="center")
        self.tree_atrasos.column("dias_atraso", width=90, anchor="center")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree_atrasos.yview)
        self.tree_atrasos.configure(yscrollcommand=scroll_y.set)
        scroll_y.pack(side="right", fill="y")
        self.tree_atrasos.pack(fill="both", expand=True)

        self.lbl_conteo_atrasos = ttk.Label(self.tab_reportes, text="", font=("Segoe UI", 10, "italic"))
        self.lbl_conteo_atrasos.pack(pady=5)

        self.cargar_reporte_atrasos()

    def cargar_reporte_atrasos(self):
        for row in self.tree_atrasos.get_children():
            self.tree_atrasos.delete(row)

        # Reporte: Préstamos atrasados (activos con vencimiento < hoy)
        filas = db.reporte_prestamos_atrasados()
        for r in filas:
            dias = int(r[7]) if r[7] is not None else 0
            self.tree_atrasos.insert("", "end", values=(r[0], r[1], r[2], r[3], r[4], r[5], r[6], f"{dias} días"))

        self.lbl_conteo_atrasos.config(text=f"Total de préstamos vencidos pendientes: {len(filas)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = BibliotecaApp(root)
    root.mainloop()
