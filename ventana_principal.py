import tkinter as tk
from tkinter import messagebox, ttk

from conexion import crear_tablas
from operaciones import (
    agregar_producto,
    editar_producto,
    iniciar_sesion,
    listar_categorias,
    listar_mermas,
    listar_productos,
    listar_proveedores,
    listar_ventas,
    obtener_producto,
    registrar_merma,
    registrar_venta,
    reporte_mermas_resumen,
    reporte_productos_bajo_stock,
    reporte_ventas_resumen,
)


def entrar():
  usuario = entrada_usuario.get()
  password = entrada_password.get()

  datos = iniciar_sesion(usuario, password)
  if datos is None:
    messagebox.showerror("Error", "Usuario o contrasena incorrectos")
    return

  messagebox.showinfo(
      "Bienvenido", f"Sesion iniciada: {datos['usuario']} ({datos['rol']})"
  )
  ventana_login.destroy()
  abrir_menu(datos)


def abrir_menu(datos):
  ventana = tk.Tk()
  ventana.title("POS Abarrotes")
  ventana.geometry("980x620")

  tk.Label(
      ventana,
      text=f"Usuario: {datos['usuario']} | Rol: {datos['rol']}",
      font=("Arial", 10, "bold"),
  ).pack(pady=6)

  pestanas = ttk.Notebook(ventana)
  pestanas.pack(fill="both", expand=True, padx=10, pady=10)

  # Pestaña Inicio
  tab_inicio = ttk.Frame(pestanas)
  pestanas.add(tab_inicio, text="Inicio")

  tk.Label(
      tab_inicio, text="Sistema de Punto de Venta - Abarrotes", font=("Arial", 12)
  ).pack(pady=15)
  tk.Label(
      tab_inicio,
      text=(
          "Modulos activos: Inventario (alta, busqueda y edicion), Mermas,"
          " Ventas y Reportes."
      ),
  ).pack()

  # Pestaña Inventario y Mermas
  tab_inv = ttk.Frame(pestanas)
  pestanas.add(tab_inv, text="Inventario y Mermas")

  # Buscador sencillo en inventario
  barra_busqueda = tk.Frame(tab_inv)
  barra_busqueda.pack(fill="x", padx=8, pady=(4, 2))

  tk.Label(barra_busqueda, text="Buscar producto:").pack(
      side="left", padx=(2, 4)
  )
  entry_buscar = tk.Entry(barra_busqueda, width=28)
  entry_buscar.pack(side="left", padx=2)

  tabla = ttk.Treeview(
      tab_inv,
      columns=(
          "id",
          "codigo",
          "nombre",
          "cat",
          "prov",
          "precio",
          "stock",
          "min",
          "desc",
      ),
      show="headings",
      height=8,
  )
  for col, texto, ancho in [
      ("id", "ID", 38),
      ("codigo", "Codigo", 80),
      ("nombre", "Producto", 150),
      ("cat", "Categoria", 95),
      ("prov", "Proveedor", 100),
      ("precio", "Precio", 65),
      ("stock", "Stock", 55),
      ("min", "Min", 45),
      ("desc", "Descripcion", 190),
  ]:
    tabla.heading(col, text=texto)
    tabla.column(col, width=ancho)
  tabla.tag_configure("bajo_stock", background="#fdecea", foreground="#9e1c1c")
  tabla.pack(fill="both", expand=True, padx=8, pady=4)

  categorias_lista = listar_categorias()
  map_categorias = {f"{cid} - {cnom}": cid for cid, cnom in categorias_lista}
  id_to_cat_label = {cid: f"{cid} - {cnom}" for cid, cnom in categorias_lista}

  proveedores_lista = listar_proveedores()
  map_proveedores = {f"{pid} - {pnom}": pid for pid, pnom in proveedores_lista}
  id_to_prov_label = {pid: f"{pid} - {pnom}" for pid, pnom in proveedores_lista}

  def cargar_tabla(_event=None):
    for item in tabla.get_children():
      tabla.delete(item)
    texto_filtro = entry_buscar.get()
    for fila in listar_productos(texto_filtro):
      stock_val = fila[6]
      min_val = fila[7]
      etiqueta = ("bajo_stock",) if stock_val <= min_val else ()
      tabla.insert("", "end", values=fila, tags=etiqueta)

  def limpiar_busqueda():
    entry_buscar.delete(0, "end")
    cargar_tabla()

  entry_buscar.bind("<KeyRelease>", cargar_tabla)
  tk.Button(barra_busqueda, text="Limpiar", command=limpiar_busqueda).pack(
      side="left", padx=4
  )

  cargar_tabla()

  # Formulario completo para agregar producto
  marco_alta = ttk.LabelFrame(tab_inv, text="Nuevo producto")
  marco_alta.pack(fill="x", padx=8, pady=3)

  fila1_alta = tk.Frame(marco_alta)
  fila1_alta.pack(fill="x", padx=4, pady=2)

  tk.Label(fila1_alta, text="Codigo:").pack(side="left", padx=(2, 2))
  entry_cod = tk.Entry(fila1_alta, width=10)
  entry_cod.pack(side="left", padx=2)

  tk.Label(fila1_alta, text="Nombre:").pack(side="left", padx=(6, 2))
  entry_nom = tk.Entry(fila1_alta, width=18)
  entry_nom.pack(side="left", padx=2)

  tk.Label(fila1_alta, text="Categoria:").pack(side="left", padx=(6, 2))
  combo_cat = ttk.Combobox(
      fila1_alta, values=list(map_categorias.keys()), state="readonly", width=16
  )
  if map_categorias:
    combo_cat.current(0)
  combo_cat.pack(side="left", padx=2)

  tk.Label(fila1_alta, text="Proveedor:").pack(side="left", padx=(6, 2))
  combo_prov = ttk.Combobox(
      fila1_alta,
      values=list(map_proveedores.keys()),
      state="readonly",
      width=16,
  )
  if map_proveedores:
    combo_prov.current(0)
  combo_prov.pack(side="left", padx=2)

  fila2_alta = tk.Frame(marco_alta)
  fila2_alta.pack(fill="x", padx=4, pady=2)

  tk.Label(fila2_alta, text="Precio:").pack(side="left", padx=(2, 2))
  entry_pre = tk.Entry(fila2_alta, width=7)
  entry_pre.pack(side="left", padx=2)

  tk.Label(fila2_alta, text="Stock:").pack(side="left", padx=(6, 2))
  entry_stk = tk.Entry(fila2_alta, width=6)
  entry_stk.pack(side="left", padx=2)

  tk.Label(fila2_alta, text="Stock min:").pack(side="left", padx=(6, 2))
  entry_min = tk.Entry(fila2_alta, width=6)
  entry_min.pack(side="left", padx=2)
  entry_min.insert(0, "5")

  tk.Label(fila2_alta, text="Descripcion:").pack(side="left", padx=(6, 2))
  entry_desc = tk.Entry(fila2_alta, width=28)
  entry_desc.pack(side="left", padx=2)

  def guardar_producto():
    try:
      precio = float(entry_pre.get())
      stock = int(entry_stk.get())
      stock_min = int(entry_min.get() or 5)
    except ValueError:
      messagebox.showerror(
          "Error", "Precio, stock y stock minimo deben ser numeros."
      )
      return

    if not combo_cat.get() or not combo_prov.get():
      messagebox.showerror("Error", "Selecciona una categoria y un proveedor.")
      return

    ok, msg = agregar_producto(
        entry_cod.get(),
        entry_nom.get(),
        categoria_id=map_categorias[combo_cat.get()],
        proveedor_id=map_proveedores[combo_prov.get()],
        precio=precio,
        stock=stock,
        stock_minimo=stock_min,
        descripcion=entry_desc.get(),
    )
    if ok:
      messagebox.showinfo("Inventario", msg)
      entry_cod.delete(0, "end")
      entry_nom.delete(0, "end")
      entry_pre.delete(0, "end")
      entry_stk.delete(0, "end")
      entry_min.delete(0, "end")
      entry_min.insert(0, "5")
      entry_desc.delete(0, "end")
      cargar_tabla()
      cargar_reportes()
    else:
      messagebox.showerror("Error", msg)

  tk.Button(fila2_alta, text="Agregar", command=guardar_producto).pack(
      side="left", padx=8
  )

  # Formulario para editar producto seleccionado en la tabla
  marco_editar = ttk.LabelFrame(
      tab_inv, text="Editar producto seleccionado (selecciona una fila)"
  )
  marco_editar.pack(fill="x", padx=8, pady=3)

  fila1_ed = tk.Frame(marco_editar)
  fila1_ed.pack(fill="x", padx=4, pady=2)

  lbl_ed_id = tk.Label(
      fila1_ed, text="ID: -", font=("Arial", 9, "bold"), width=7
  )
  lbl_ed_id.pack(side="left", padx=(2, 4))

  tk.Label(fila1_ed, text="Codigo:").pack(side="left", padx=(2, 2))
  entry_ed_cod = tk.Entry(fila1_ed, width=10)
  entry_ed_cod.pack(side="left", padx=2)

  tk.Label(fila1_ed, text="Nombre:").pack(side="left", padx=(6, 2))
  entry_ed_nom = tk.Entry(fila1_ed, width=18)
  entry_ed_nom.pack(side="left", padx=2)

  tk.Label(fila1_ed, text="Categoria:").pack(side="left", padx=(6, 2))
  combo_ed_cat = ttk.Combobox(
      fila1_ed, values=list(map_categorias.keys()), state="readonly", width=16
  )
  combo_ed_cat.pack(side="left", padx=2)

  tk.Label(fila1_ed, text="Proveedor:").pack(side="left", padx=(6, 2))
  combo_ed_prov = ttk.Combobox(
      fila1_ed, values=list(map_proveedores.keys()), state="readonly", width=16
  )
  combo_ed_prov.pack(side="left", padx=2)

  fila2_ed = tk.Frame(marco_editar)
  fila2_ed.pack(fill="x", padx=4, pady=2)

  tk.Label(fila2_ed, text="Precio:").pack(side="left", padx=(2, 2))
  entry_ed_pre = tk.Entry(fila2_ed, width=7)
  entry_ed_pre.pack(side="left", padx=2)

  tk.Label(fila2_ed, text="Stock:").pack(side="left", padx=(6, 2))
  entry_ed_stk = tk.Entry(fila2_ed, width=6)
  entry_ed_stk.pack(side="left", padx=2)

  tk.Label(fila2_ed, text="Stock min:").pack(side="left", padx=(6, 2))
  entry_ed_min = tk.Entry(fila2_ed, width=6)
  entry_ed_min.pack(side="left", padx=2)

  tk.Label(fila2_ed, text="Descripcion:").pack(side="left", padx=(6, 2))
  entry_ed_desc = tk.Entry(fila2_ed, width=26)
  entry_ed_desc.pack(side="left", padx=2)

  producto_en_edicion = {"id": None}

  def limpiar_edicion():
    producto_en_edicion["id"] = None
    lbl_ed_id.config(text="ID: -")
    for campo in (
        entry_ed_cod,
        entry_ed_nom,
        entry_ed_pre,
        entry_ed_stk,
        entry_ed_min,
        entry_ed_desc,
    ):
      campo.delete(0, "end")
    combo_ed_cat.set("")
    combo_ed_prov.set("")

  def cargar_producto_seleccionado(_event=None):
    seleccion = tabla.selection()
    if not seleccion:
      return
    valores = tabla.item(seleccion[0], "values")
    if not valores:
      return
    prod = obtener_producto(int(valores[0]))
    if not prod:
      return
    producto_en_edicion["id"] = prod["id"]
    lbl_ed_id.config(text=f"ID: {prod['id']}")

    entry_ed_cod.delete(0, "end")
    entry_ed_cod.insert(0, prod["codigo"])

    entry_ed_nom.delete(0, "end")
    entry_ed_nom.insert(0, prod["nombre"])

    combo_ed_cat.set(id_to_cat_label.get(prod["categoria_id"], ""))
    combo_ed_prov.set(id_to_prov_label.get(prod["proveedor_id"], ""))

    entry_ed_pre.delete(0, "end")
    entry_ed_pre.insert(0, str(prod["precio"]))

    entry_ed_stk.delete(0, "end")
    entry_ed_stk.insert(0, str(prod["stock"]))

    entry_ed_min.delete(0, "end")
    entry_ed_min.insert(0, str(prod["stock_minimo"]))

    entry_ed_desc.delete(0, "end")
    entry_ed_desc.insert(0, prod["descripcion"])

    # Si el campo de merma esta vacio, coloca el ID del producto seleccionado
    if not entry_id.get().strip():
      entry_id.insert(0, str(prod["id"]))

  tabla.bind("<<TreeviewSelect>>", cargar_producto_seleccionado)

  def guardar_edicion():
    if producto_en_edicion["id"] is None:
      messagebox.showwarning(
          "Editar producto", "Selecciona primero un producto en la tabla."
      )
      return
    try:
      precio = float(entry_ed_pre.get())
      stock = int(entry_ed_stk.get())
      stock_min = int(entry_ed_min.get())
    except ValueError:
      messagebox.showerror(
          "Error", "Precio, stock y stock minimo deben ser numeros."
      )
      return

    if not combo_ed_cat.get() or not combo_ed_prov.get():
      messagebox.showerror("Error", "Selecciona una categoria y un proveedor.")
      return

    ok, msg = editar_producto(
        id_producto=producto_en_edicion["id"],
        codigo=entry_ed_cod.get(),
        nombre=entry_ed_nom.get(),
        categoria_id=map_categorias[combo_ed_cat.get()],
        proveedor_id=map_proveedores[combo_ed_prov.get()],
        precio=precio,
        stock=stock,
        stock_minimo=stock_min,
        descripcion=entry_ed_desc.get(),
    )
    if ok:
      messagebox.showinfo("Inventario", msg)
      limpiar_edicion()
      cargar_tabla()
      cargar_reportes()
    else:
      messagebox.showerror("Error", msg)

  tk.Button(fila2_ed, text="Guardar cambios", command=guardar_edicion).pack(
      side="left", padx=(8, 4)
  )
  tk.Button(fila2_ed, text="Limpiar", command=limpiar_edicion).pack(
      side="left", padx=2
  )

  # Formulario sencillo para registrar merma
  marco_merma = ttk.LabelFrame(tab_inv, text="Registrar merma")
  marco_merma.pack(fill="x", padx=8, pady=3)

  tk.Label(marco_merma, text="ID Prod:").pack(side="left", padx=(4, 2))
  entry_id = tk.Entry(marco_merma, width=6)
  entry_id.pack(side="left", padx=2)

  tk.Label(marco_merma, text="Cantidad:").pack(side="left", padx=(6, 2))
  entry_cant = tk.Entry(marco_merma, width=6)
  entry_cant.pack(side="left", padx=2)

  tk.Label(marco_merma, text="Motivo:").pack(side="left", padx=(6, 2))
  entry_mot = tk.Entry(marco_merma, width=22)
  entry_mot.pack(side="left", padx=2)

  def guardar_merma():
    try:
      id_p = int(entry_id.get())
      cant = int(entry_cant.get())
    except ValueError:
      messagebox.showerror("Error", "ID y cantidad deben ser numeros enteros.")
      return

    ok, msg = registrar_merma(id_p, cant, entry_mot.get())
    if ok:
      messagebox.showinfo("Merma", msg)
      entry_id.delete(0, "end")
      entry_cant.delete(0, "end")
      entry_mot.delete(0, "end")
      cargar_tabla()
      cargar_reportes()
    else:
      messagebox.showerror("Merma", msg)

  tk.Button(marco_merma, text="Registrar merma", command=guardar_merma).pack(
      side="left", padx=6
  )

  # Pestaña Ventas
  tab_ventas = ttk.Frame(pestanas)
  pestanas.add(tab_ventas, text="Ventas")

  marco_venta = ttk.LabelFrame(tab_ventas, text="Cobro rapido")
  marco_venta.pack(fill="x", padx=10, pady=10)

  tk.Label(marco_venta, text="ID Prod:").pack(side="left", padx=(6, 2))
  entry_v_id = tk.Entry(marco_venta, width=6)
  entry_v_id.pack(side="left", padx=2)

  tk.Label(marco_venta, text="Cantidad:").pack(side="left", padx=(8, 2))
  entry_v_cant = tk.Entry(marco_venta, width=6)
  entry_v_cant.pack(side="left", padx=2)
  entry_v_cant.insert(0, "1")

  tk.Label(marco_venta, text="Descuento ($):").pack(side="left", padx=(8, 2))
  entry_v_desc = tk.Entry(marco_venta, width=7)
  entry_v_desc.pack(side="left", padx=2)
  entry_v_desc.insert(0, "0")

  tk.Label(marco_venta, text="Efectivo ($):").pack(side="left", padx=(8, 2))
  entry_v_efec = tk.Entry(marco_venta, width=8)
  entry_v_efec.pack(side="left", padx=2)

  lbl_resultado_venta = tk.Label(
      tab_ventas,
      text="Captura ID de producto, cantidad y efectivo para registrar la venta.",
      font=("Arial", 10),
  )
  lbl_resultado_venta.pack(pady=10)

  def cobrar_venta():
    try:
      id_p = int(entry_v_id.get())
      cant = int(entry_v_cant.get())
      desc = float(entry_v_desc.get() or 0)
      efec_texto = entry_v_efec.get().strip()
      efec = float(efec_texto) if efec_texto else None
    except ValueError:
      messagebox.showerror(
          "Error", "Revisa que ID, cantidad, descuento y efectivo sean validos."
      )
      return

    ok, msg = registrar_venta(
        datos["id"],
        [{"producto_id": id_p, "cantidad": cant}],
        descuento=desc,
        efectivo=efec,
    )
    lbl_resultado_venta.config(text=msg)
    if ok:
      messagebox.showinfo("Venta", msg)
      entry_v_id.delete(0, "end")
      entry_v_efec.delete(0, "end")
      cargar_tabla()
      cargar_reportes()
    else:
      messagebox.showerror("Venta", msg)

  tk.Button(
      marco_venta,
      text="Registrar venta",
      command=cobrar_venta,
      bg="#2e7d32",
      fg="white",
  ).pack(side="left", padx=8)

  # Pestaña Reportes
  tab_rep = ttk.Frame(pestanas)
  pestanas.add(tab_rep, text="Reportes")

  lbl_resumen = tk.Label(
      tab_rep, text="", font=("Arial", 10, "bold"), justify="left"
  )
  lbl_resumen.pack(anchor="w", padx=10, pady=(6, 2))

  tk.Label(tab_rep, text="Ventas registradas", font=("Arial", 10, "bold")).pack(
      anchor="w", padx=10, pady=(4, 2)
  )
  tabla_ventas = ttk.Treeview(
      tab_rep,
      columns=(
          "id",
          "fecha",
          "cajero",
          "subtotal",
          "descuento",
          "total",
          "efectivo",
          "cambio",
      ),
      show="headings",
      height=5,
  )
  for col, texto, ancho in [
      ("id", "ID", 40),
      ("fecha", "Fecha", 135),
      ("cajero", "Cajero", 85),
      ("subtotal", "Subtotal", 75),
      ("descuento", "Desc.", 65),
      ("total", "Total", 75),
      ("efectivo", "Efectivo", 75),
      ("cambio", "Cambio", 75),
  ]:
    tabla_ventas.heading(col, text=texto)
    tabla_ventas.column(col, width=ancho)
  tabla_ventas.pack(fill="x", padx=10, pady=2)

  tk.Label(tab_rep, text="Mermas registradas", font=("Arial", 10, "bold")).pack(
      anchor="w", padx=10, pady=(6, 2)
  )
  tabla_mermas = ttk.Treeview(
      tab_rep,
      columns=("id", "producto", "cantidad", "motivo", "fecha"),
      show="headings",
      height=4,
  )
  for col, texto, ancho in [
      ("id", "ID", 40),
      ("producto", "Producto", 180),
      ("cantidad", "Cantidad", 75),
      ("motivo", "Motivo", 180),
      ("fecha", "Fecha", 135),
  ]:
    tabla_mermas.heading(col, text=texto)
    tabla_mermas.column(col, width=ancho)
  tabla_mermas.pack(fill="x", padx=10, pady=2)

  tk.Label(
      tab_rep,
      text="Productos en o bajo stock minimo",
      font=("Arial", 10, "bold"),
  ).pack(anchor="w", padx=10, pady=(6, 2))
  tabla_bajo = ttk.Treeview(
      tab_rep,
      columns=(
          "id",
          "codigo",
          "nombre",
          "cat",
          "prov",
          "stock",
          "min",
          "desc",
      ),
      show="headings",
      height=4,
  )
  for col, texto, ancho in [
      ("id", "ID", 38),
      ("codigo", "Codigo", 75),
      ("nombre", "Producto", 150),
      ("cat", "Categoria", 90),
      ("prov", "Proveedor", 95),
      ("stock", "Stock", 55),
      ("min", "Min", 45),
      ("desc", "Descripcion", 170),
  ]:
    tabla_bajo.heading(col, text=texto)
    tabla_bajo.column(col, width=ancho)
  tabla_bajo.pack(fill="x", padx=10, pady=2)

  def cargar_reportes():
    res_v = reporte_ventas_resumen()
    res_m = reporte_mermas_resumen()
    lbl_resumen.config(
        text=(
            f"Ventas: {res_v['total_ventas']} | Ingresos totales:"
            f" ${res_v['ingresos_totales']:.2f} (Desc.:"
            f" ${res_v['descuentos']:.2f}) | Mermas: {res_m['total_registros']}"
            f" ({res_m['unidades_mermadas']} uds)"
        )
    )

    for item in tabla_ventas.get_children():
      tabla_ventas.delete(item)
    for fila in listar_ventas():
      tabla_ventas.insert("", "end", values=fila)

    for item in tabla_mermas.get_children():
      tabla_mermas.delete(item)
    for fila in listar_mermas():
      tabla_mermas.insert("", "end", values=fila)

    for item in tabla_bajo.get_children():
      tabla_bajo.delete(item)
    for fila in reporte_productos_bajo_stock():
      tabla_bajo.insert("", "end", values=fila)

  cargar_reportes()
  tk.Button(tab_rep, text="Actualizar reportes", command=cargar_reportes).pack(
      pady=6
  )

  ventana.mainloop()


crear_tablas()

ventana_login = tk.Tk()
ventana_login.title("Iniciar sesion")
ventana_login.geometry("300x180")

tk.Label(ventana_login, text="Usuario:").pack(pady=(12, 2))
entrada_usuario = tk.Entry(ventana_login)
entrada_usuario.pack()
entrada_usuario.insert(0, "admin")

tk.Label(ventana_login, text="Contrasena:").pack(pady=(8, 2))
entrada_password = tk.Entry(ventana_login, show="*")
entrada_password.pack()
entrada_password.insert(0, "1234")

tk.Button(ventana_login, text="Entrar", command=entrar).pack(pady=15)

ventana_login.mainloop()