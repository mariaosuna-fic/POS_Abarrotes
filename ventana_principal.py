import tkinter as tk
from tkinter import messagebox, ttk

from conexion import crear_tablas
from operaciones import (
    agregar_producto,
    cambiar_estado_usuario,
    construir_texto_ticket,
    editar_producto,
    editar_usuario,
    generar_archivo_ticket,
    iniciar_sesion,
    listar_categorias,
    listar_mermas,
    listar_productos,
    listar_proveedores,
    listar_usuarios,
    listar_ventas,
    obtener_producto,
    registrar_merma,
    registrar_usuario,
    registrar_venta,
    reporte_mermas_resumen,
    reporte_productos_bajo_stock,
    reporte_ventas_resumen,
    sugerir_siguiente_codigo_usuario,
)


def mostrar_ventana_ticket(parent, venta_id):
  ruta = generar_archivo_ticket(venta_id)
  texto = construir_texto_ticket(venta_id)
  if not texto:
    messagebox.showerror("Ticket", f"No se encontro la venta #{venta_id}.")
    return

  win = tk.Toplevel(parent)
  win.title(f"Ticket de venta #{venta_id}")
  win.geometry("420x470")

  txt = tk.Text(win, font=("Consolas", 10), wrap="none", padx=10, pady=10)
  txt.pack(fill="both", expand=True)
  txt.insert("1.0", texto)
  txt.config(state="disabled")

  pie = tk.Frame(win)
  pie.pack(fill="x", padx=10, pady=6)

  if ruta:
    tk.Label(
        pie, text=f"Guardado en: {ruta}", font=("Arial", 8), fg="#444444"
    ).pack(side="left")

  tk.Button(pie, text="Cerrar", command=win.destroy).pack(side="right")


def abrir_menu(datos):
  ventana = tk.Tk()
  ventana.title("POS Abarrotes")
  ventana.geometry("1000x650")

  es_admin = datos["rol"] == "Administrador"

  barra_superior = tk.Frame(ventana)
  barra_superior.pack(fill="x", padx=10, pady=(6, 0))

  lbl_cabecera = tk.Label(
      barra_superior,
      text=(
          f"Usuario: {datos['usuario']} ({datos['codigo']}) | Nombre:"
          f" {datos['nombre_completo']} | Rol: {datos['rol']}"
      ),
      font=("Arial", 10, "bold"),
  )
  lbl_cabecera.pack(side="left")

  def cerrar_sesion():
    if messagebox.askyesno(
        "Cerrar sesion",
        f"¿Deseas cerrar la sesion de {datos['usuario']}?",
    ):
      ventana.destroy()
      mostrar_login()

  tk.Button(
      barra_superior,
      text="Cerrar sesion",
      command=cerrar_sesion,
      bg="#c62828",
      fg="white",
  ).pack(side="right")

  pestanas = ttk.Notebook(ventana)
  pestanas.pack(fill="both", expand=True, padx=10, pady=10)

  # Pestaña Inicio
  tab_inicio = ttk.Frame(pestanas)
  pestanas.add(tab_inicio, text="Inicio")

  tk.Label(
      tab_inicio, text="Sistema de Punto de Venta - Abarrotes", font=("Arial", 12)
  ).pack(pady=15)

  actualizar_buscador_ventas = None
  cargar_tabla = lambda _event=None: None
  cargar_reportes = lambda: None

  # Pestaña Inventario y Mermas (solo visible para Administrador)
  if es_admin:
    tab_inv = ttk.Frame(pestanas)
    pestanas.add(tab_inv, text="Inventario y Mermas")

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
    tabla.tag_configure(
        "bajo_stock", background="#fdecea", foreground="#9e1c1c"
    )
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
      if callable(actualizar_buscador_ventas):
        actualizar_buscador_ventas()

    def limpiar_busqueda():
      entry_buscar.delete(0, "end")
      cargar_tabla()

    entry_buscar.bind("<KeyRelease>", cargar_tabla)
    tk.Button(barra_busqueda, text="Limpiar", command=limpiar_busqueda).pack(
        side="left", padx=4
    )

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
        fila1_alta,
        values=list(map_categorias.keys()),
        state="readonly",
        width=16,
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
        messagebox.showerror(
            "Error", "Selecciona una categoria y un proveedor."
        )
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
        fila1_ed,
        values=list(map_proveedores.keys()),
        state="readonly",
        width=16,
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

#Nota: Corregir el autollenado de ID en mermas
      entry_id.delete(0, "end")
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
        messagebox.showerror(
            "Error", "Selecciona una categoria y un proveedor."
        )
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
        messagebox.showerror(
            "Error", "ID y cantidad deben ser numeros enteros."
        )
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

  # Pestaña Ventas (disponible para Cajero y Administrador)
  tab_ventas = ttk.Frame(pestanas)
  pestanas.add(tab_ventas, text="Ventas")

  marco_buscar_venta = ttk.LabelFrame(
      tab_ventas, text="1. Buscar y seleccionar productos"
  )
  marco_buscar_venta.pack(fill="x", padx=10, pady=(6, 3))

  tk.Label(marco_buscar_venta, text="Buscar:").pack(side="left", padx=(6, 2))
  entry_v_buscar = tk.Entry(marco_buscar_venta, width=28)
  entry_v_buscar.pack(side="left", padx=2)

  tabla_v_prod = ttk.Treeview(
      tab_ventas,
      columns=("id", "codigo", "nombre", "precio", "stock"),
      show="headings",
      height=5,
  )
  for col, texto, ancho in [
      ("id", "ID", 45),
      ("codigo", "Codigo", 95),
      ("nombre", "Producto", 260),
      ("precio", "Precio", 85),
      ("stock", "Stock", 75),
  ]:
    tabla_v_prod.heading(col, text=texto)
    tabla_v_prod.column(col, width=ancho)
  tabla_v_prod.pack(fill="x", padx=10, pady=2)

  def actualizar_buscador_ventas(_event=None):
    for item in tabla_v_prod.get_children():
      tabla_v_prod.delete(item)
    for fila in listar_productos(entry_v_buscar.get()):
      tabla_v_prod.insert(
          "", "end", values=(fila[0], fila[1], fila[2], fila[5], fila[6])
      )

  def limpiar_buscador_venta():
    entry_v_buscar.delete(0, "end")
    actualizar_buscador_ventas()

  entry_v_buscar.bind("<KeyRelease>", actualizar_buscador_ventas)
  tk.Button(
      marco_buscar_venta, text="Limpiar", command=limpiar_buscador_venta
  ).pack(side="left", padx=4)

  marco_agregar_carrito = ttk.LabelFrame(
      tab_ventas, text="2. Agregar producto y cantidad al carrito"
  )
  marco_agregar_carrito.pack(fill="x", padx=10, pady=3)

  tk.Label(marco_agregar_carrito, text="ID Prod:").pack(side="left", padx=(6, 2))
  entry_v_id = tk.Entry(marco_agregar_carrito, width=6)
  entry_v_id.pack(side="left", padx=2)

  tk.Label(marco_agregar_carrito, text="Cantidad:").pack(
      side="left", padx=(8, 2)
  )
  entry_v_cant = tk.Entry(marco_agregar_carrito, width=6)
  entry_v_cant.pack(side="left", padx=2)
  entry_v_cant.insert(0, "1")

  carrito_venta = []

  tabla_carrito = ttk.Treeview(
      tab_ventas,
      columns=("id", "nombre", "precio", "cantidad", "importe"),
      show="headings",
      height=5,
  )
  for col, texto, ancho in [
      ("id", "ID", 45),
      ("nombre", "Producto en carrito", 260),
      ("precio", "Precio", 85),
      ("cantidad", "Cantidad", 75),
      ("importe", "Importe", 90),
  ]:
    tabla_carrito.heading(col, text=texto)
    tabla_carrito.column(col, width=ancho)
  tabla_carrito.pack(fill="both", expand=True, padx=10, pady=3)

  marco_cobro = ttk.LabelFrame(tab_ventas, text="3. Total y cobro")
  marco_cobro.pack(fill="x", padx=10, pady=(3, 6))

  lbl_total_carrito = tk.Label(
      marco_cobro,
      text="Subtotal: $0.00 | Desc.: $0.00 | Total: $0.00",
      font=("Arial", 10, "bold"),
  )
  lbl_total_carrito.pack(side="left", padx=(6, 10))

  tk.Label(marco_cobro, text="Desc. (%):").pack(side="left", padx=(4, 2))
  entry_v_desc_pct = tk.Entry(marco_cobro, width=5)
  entry_v_desc_pct.pack(side="left", padx=2)
  entry_v_desc_pct.insert(0, "0")

  tk.Label(marco_cobro, text="Metodo:").pack(side="left", padx=(6, 2))
  combo_metodo_pago = ttk.Combobox(
      marco_cobro,
      values=["Efectivo", "Tarjeta"],
      state="readonly",
      width=9,
  )
  combo_metodo_pago.current(0)
  combo_metodo_pago.pack(side="left", padx=2)

  tk.Label(marco_cobro, text="Efectivo ($):").pack(side="left", padx=(6, 2))
  entry_v_efec = tk.Entry(marco_cobro, width=8)
  entry_v_efec.pack(side="left", padx=2)

  def cambiar_metodo_pago(_event=None):
    if combo_metodo_pago.get() == "Tarjeta":
      entry_v_efec.delete(0, "end")
      entry_v_efec.config(state="disabled")
    else:
      entry_v_efec.config(state="normal")

  combo_metodo_pago.bind("<<ComboboxSelected>>", cambiar_metodo_pago)

  def refrescar_carrito(_event=None):
    for item in tabla_carrito.get_children():
      tabla_carrito.delete(item)
    subtotal = 0.0
    for item in carrito_venta:
      imp = round(item["precio"] * item["cantidad"], 2)
      subtotal = round(subtotal + imp, 2)
      tabla_carrito.insert(
          "",
          "end",
          values=(
              item["producto_id"],
              item["nombre"],
              f"{item['precio']:.2f}",
              item["cantidad"],
              f"{imp:.2f}",
          ),
      )
    try:
      pct = float(entry_v_desc_pct.get() or 0)
      pct = min(100.0, max(0.0, pct))
    except ValueError:
      pct = 0.0
    descuento_monto = round(subtotal * (pct / 100.0), 2)
    total = round(max(0.0, subtotal - descuento_monto), 2)
    lbl_total_carrito.config(
        text=(
            f"Subtotal: ${subtotal:.2f} | Desc.: ${descuento_monto:.2f} |"
            f" Total: ${total:.2f}"
        )
    )

  entry_v_desc_pct.bind("<KeyRelease>", refrescar_carrito)

  def seleccionar_producto_venta(_event=None):
    seleccion = tabla_v_prod.selection()
    if not seleccion:
      return
    valores = tabla_v_prod.item(seleccion[0], "values")
    if not valores:
      return
    entry_v_id.delete(0, "end")
    entry_v_id.insert(0, str(valores[0]))
    if not entry_v_cant.get().strip():
      entry_v_cant.insert(0, "1")

  tabla_v_prod.bind("<<TreeviewSelect>>", seleccionar_producto_venta)

  def agregar_al_carrito():
    try:
      id_p = int(entry_v_id.get())
      cant = int(entry_v_cant.get())
    except ValueError:
      messagebox.showerror("Error", "ID y cantidad deben ser numeros enteros.")
      return

    if cant <= 0:
      messagebox.showerror("Error", "La cantidad debe ser mayor a cero.")
      return

    prod = obtener_producto(id_p)
    if not prod:
      messagebox.showerror("Error", f"No existe un producto con ID {id_p}.")
      return

    existente = next(
        (x for x in carrito_venta if x["producto_id"] == id_p), None
    )
    cantidad_total = cant + (existente["cantidad"] if existente else 0)
    if cantidad_total > prod["stock"]:
      messagebox.showerror(
          "Stock insuficiente",
          f"{prod['nombre']} solo tiene {prod['stock']} disponibles.",
      )
      return

    if existente:
      existente["cantidad"] = cantidad_total
    else:
      carrito_venta.append({
          "producto_id": prod["id"],
          "nombre": prod["nombre"],
          "precio": float(prod["precio"]),
          "cantidad": cant,
      })

    entry_v_id.delete(0, "end")
    entry_v_cant.delete(0, "end")
    entry_v_cant.insert(0, "1")
    refrescar_carrito()

  def quitar_del_carrito():
    seleccion = tabla_carrito.selection()
    if not seleccion:
      messagebox.showwarning(
          "Carrito", "Selecciona un producto del carrito para quitarlo."
      )
      return
    valores = tabla_carrito.item(seleccion[0], "values")
    id_quitar = int(valores[0])
    carrito_venta[:] = [
        x for x in carrito_venta if x["producto_id"] != id_quitar
    ]
    refrescar_carrito()

  def vaciar_carrito():
    carrito_venta.clear()
    refrescar_carrito()

  tk.Button(
      marco_agregar_carrito,
      text="Agregar al carrito",
      command=agregar_al_carrito,
  ).pack(side="left", padx=6)
  tk.Button(
      marco_agregar_carrito,
      text="Quitar seleccionado",
      command=quitar_del_carrito,
  ).pack(side="left", padx=4)
  tk.Button(
      marco_agregar_carrito, text="Vaciar carrito", command=vaciar_carrito
  ).pack(side="left", padx=4)

  lbl_resultado_venta = tk.Label(
      tab_ventas,
      text=(
          "Agrega productos, elige Efectivo o Tarjeta y pulsa Registrar venta."
      ),
      font=("Arial", 9),
  )
  lbl_resultado_venta.pack(pady=(0, 4))

  def cobrar_venta():
    if not carrito_venta:
      messagebox.showwarning(
          "Venta", "Agrega al menos un producto al carrito antes de cobrar."
      )
      return
    try:
      pct = float(entry_v_desc_pct.get() or 0)
      if pct < 0 or pct > 100:
        messagebox.showerror(
            "Error", "El descuento en porcentaje debe estar entre 0 y 100."
        )
        return
      metodo = combo_metodo_pago.get() or "Efectivo"
      if metodo == "Tarjeta":
        efec = None
      else:
        efec_texto = entry_v_efec.get().strip()
        efec = float(efec_texto) if efec_texto else None
    except ValueError:
      messagebox.showerror(
          "Error", "Revisa que porcentaje de descuento y efectivo sean validos."
      )
      return

    subtotal = round(
        sum(x["precio"] * x["cantidad"] for x in carrito_venta), 2
    )
    descuento_monto = round(subtotal * (pct / 100.0), 2)

    items_venta = [
        {"producto_id": x["producto_id"], "cantidad": x["cantidad"]}
        for x in carrito_venta
    ]
    ok, msg, venta_id = registrar_venta(
        datos["id"],
        items_venta,
        descuento=descuento_monto,
        efectivo=efec,
        metodo_pago=metodo,
    )
    lbl_resultado_venta.config(text=msg)
    if ok:
      messagebox.showinfo("Venta", msg)
      carrito_venta.clear()
      entry_v_desc_pct.delete(0, "end")
      entry_v_desc_pct.insert(0, "0")
      combo_metodo_pago.current(0)
      entry_v_efec.config(state="normal")
      entry_v_efec.delete(0, "end")
      refrescar_carrito()
      cargar_tabla()
      cargar_reportes()
      if venta_id is not None:
        mostrar_ventana_ticket(ventana, venta_id)
    else:
      messagebox.showerror("Venta", msg)

  tk.Button(
      marco_cobro,
      text="Registrar venta",
      command=cobrar_venta,
      bg="#2e7d32",
      fg="white",
  ).pack(side="left", padx=8)

  # Pestaña Reportes (solo visible para Administrador)
  if es_admin:
    tab_rep = ttk.Frame(pestanas)
    pestanas.add(tab_rep, text="Reportes")

    lbl_resumen = tk.Label(
        tab_rep, text="", font=("Arial", 10, "bold"), justify="left"
    )
    lbl_resumen.pack(anchor="w", padx=10, pady=(6, 2))

    fila_titulo_ventas = tk.Frame(tab_rep)
    fila_titulo_ventas.pack(fill="x", padx=10, pady=(4, 2))
    tk.Label(
        fila_titulo_ventas, text="Ventas registradas", font=("Arial", 10, "bold")
    ).pack(side="left")

    def ver_ticket_seleccionado():
      seleccion = tabla_ventas.selection()
      if not seleccion:
        messagebox.showwarning(
            "Ticket", "Selecciona una venta en la tabla para ver su ticket."
        )
        return
      valores = tabla_ventas.item(seleccion[0], "values")
      if valores:
        mostrar_ventana_ticket(ventana, int(valores[0]))

    tk.Button(
        fila_titulo_ventas, text="Ver ticket", command=ver_ticket_seleccionado
    ).pack(side="right")

    tabla_ventas = ttk.Treeview(
        tab_rep,
        columns=(
            "id",
            "fecha",
            "cajero",
            "subtotal",
            "descuento",
            "total",
            "metodo",
            "efectivo",
            "cambio",
        ),
        show="headings",
        height=5,
    )
    for col, texto, ancho in [
        ("id", "ID", 38),
        ("fecha", "Fecha", 130),
        ("cajero", "Cajero", 80),
        ("subtotal", "Subtotal", 70),
        ("descuento", "Desc.", 60),
        ("total", "Total", 70),
        ("metodo", "Metodo", 75),
        ("efectivo", "Pagado", 70),
        ("cambio", "Cambio", 70),
    ]:
      tabla_ventas.heading(col, text=texto)
      tabla_ventas.column(col, width=ancho)
    tabla_ventas.pack(fill="x", padx=10, pady=2)

    tk.Label(
        tab_rep, text="Mermas registradas", font=("Arial", 10, "bold")
    ).pack(anchor="w", padx=10, pady=(6, 2))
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
              f" ${res_v['descuentos']:.2f}) | Mermas:"
              f" {res_m['total_registros']} ({res_m['unidades_mermadas']} uds)"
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

    tk.Button(
        tab_rep, text="Actualizar reportes", command=cargar_reportes
    ).pack(pady=6)

  # Pestaña Usuarios (solo visible para Administrador)
  if es_admin:
    tab_usuarios = ttk.Frame(pestanas)
    pestanas.add(tab_usuarios, text="Usuarios")

    barra_usr_top = tk.Frame(tab_usuarios)
    barra_usr_top.pack(fill="x", padx=10, pady=(6, 2))
    tk.Label(
        barra_usr_top,
        text="Usuarios registrados en el sistema",
        font=("Arial", 10, "bold"),
    ).pack(side="left")

    tabla_usuarios = ttk.Treeview(
        tab_usuarios,
        columns=("id", "codigo", "usuario", "nombre", "rol", "estado"),
        show="headings",
        height=6,
    )
    for col, texto, ancho in [
        ("id", "ID", 45),
        ("codigo", "Codigo", 95),
        ("usuario", "Usuario", 130),
        ("nombre", "Nombre completo", 240),
        ("rol", "Rol", 120),
        ("estado", "Estado", 90),
    ]:
      tabla_usuarios.heading(col, text=texto)
      tabla_usuarios.column(col, width=ancho)
    tabla_usuarios.pack(fill="both", expand=True, padx=10, pady=3)

    def cargar_usuarios():
      for item in tabla_usuarios.get_children():
        tabla_usuarios.delete(item)
      for fila in listar_usuarios():
        tabla_usuarios.insert("", "end", values=fila)

    def alternar_estado_usuario():
      seleccion = tabla_usuarios.selection()
      if not seleccion:
        messagebox.showwarning(
            "Usuarios", "Selecciona primero un usuario de la tabla."
        )
        return
      valores = tabla_usuarios.item(seleccion[0], "values")
      ok, msg = cambiar_estado_usuario(int(valores[0]), datos["id"])
      if ok:
        messagebox.showinfo("Usuarios", msg)
        cargar_usuarios()
      else:
        messagebox.showerror("Usuarios", msg)

    tk.Button(
        barra_usr_top,
        text="Activar / Desactivar seleccionado",
        command=alternar_estado_usuario,
    ).pack(side="right")

    # Formulario para registrar nuevo usuario
    marco_nuevo_usr = ttk.LabelFrame(
        tab_usuarios, text="Registrar nuevo usuario"
    )
    marco_nuevo_usr.pack(fill="x", padx=10, pady=3)

    fila1_usr = tk.Frame(marco_nuevo_usr)
    fila1_usr.pack(fill="x", padx=6, pady=3)

    tk.Label(fila1_usr, text="Codigo:").pack(side="left", padx=(2, 2))
    entry_u_cod = tk.Entry(fila1_usr, width=11)
    entry_u_cod.pack(side="left", padx=2)
    entry_u_cod.insert(0, sugerir_siguiente_codigo_usuario())

    tk.Label(fila1_usr, text="Usuario:").pack(side="left", padx=(8, 2))
    entry_u_usr = tk.Entry(fila1_usr, width=15)
    entry_u_usr.pack(side="left", padx=2)

    tk.Label(fila1_usr, text="Nombre completo:").pack(side="left", padx=(8, 2))
    entry_u_nom = tk.Entry(fila1_usr, width=26)
    entry_u_nom.pack(side="left", padx=2)

    fila2_usr = tk.Frame(marco_nuevo_usr)
    fila2_usr.pack(fill="x", padx=6, pady=3)

    tk.Label(fila2_usr, text="Contrasena:").pack(side="left", padx=(2, 2))
    entry_u_pass = tk.Entry(fila2_usr, show="*", width=15)
    entry_u_pass.pack(side="left", padx=2)

    tk.Label(fila2_usr, text="Rol:").pack(side="left", padx=(8, 2))
    combo_u_rol = ttk.Combobox(
        fila2_usr,
        values=["Cajero", "Administrador"],
        state="readonly",
        width=15,
    )
    combo_u_rol.current(0)
    combo_u_rol.pack(side="left", padx=2)

    def guardar_nuevo_usuario():
      ok, msg = registrar_usuario(
          codigo=entry_u_cod.get(),
          usuario=entry_u_usr.get(),
          password=entry_u_pass.get(),
          rol=combo_u_rol.get(),
          nombre_completo=entry_u_nom.get(),
      )
      if ok:
        messagebox.showinfo("Usuarios", msg)
        entry_u_usr.delete(0, "end")
        entry_u_nom.delete(0, "end")
        entry_u_pass.delete(0, "end")
        combo_u_rol.current(0)
        entry_u_cod.delete(0, "end")
        entry_u_cod.insert(0, sugerir_siguiente_codigo_usuario())
        cargar_usuarios()
      else:
        messagebox.showerror("Usuarios", msg)

    tk.Button(
        fila2_usr,
        text="Registrar usuario",
        command=guardar_nuevo_usuario,
        bg="#1565c0",
        fg="white",
    ).pack(side="left", padx=10)

    # Formulario para editar usuario seleccionado
    marco_editar_usr = ttk.LabelFrame(
        tab_usuarios, text="Editar usuario seleccionado (selecciona una fila)"
    )
    marco_editar_usr.pack(fill="x", padx=10, pady=(3, 8))

    fila1_ed_usr = tk.Frame(marco_editar_usr)
    fila1_ed_usr.pack(fill="x", padx=6, pady=3)

    lbl_ed_usr_id = tk.Label(
        fila1_ed_usr, text="ID: -", font=("Arial", 9, "bold"), width=7
    )
    lbl_ed_usr_id.pack(side="left", padx=(2, 4))

    tk.Label(fila1_ed_usr, text="Codigo:").pack(side="left", padx=(2, 2))
    entry_ed_u_cod = tk.Entry(fila1_ed_usr, width=11)
    entry_ed_u_cod.pack(side="left", padx=2)

    tk.Label(fila1_ed_usr, text="Usuario:").pack(side="left", padx=(8, 2))
    entry_ed_u_usr = tk.Entry(fila1_ed_usr, width=15)
    entry_ed_u_usr.pack(side="left", padx=2)

    tk.Label(fila1_ed_usr, text="Nombre completo:").pack(
        side="left", padx=(8, 2)
    )
    entry_ed_u_nom = tk.Entry(fila1_ed_usr, width=24)
    entry_ed_u_nom.pack(side="left", padx=2)

    fila2_ed_usr = tk.Frame(marco_editar_usr)
    fila2_ed_usr.pack(fill="x", padx=6, pady=3)

    tk.Label(fila2_ed_usr, text="Nueva contrasena (opcional):").pack(
        side="left", padx=(2, 2)
    )
    entry_ed_u_pass = tk.Entry(fila2_ed_usr, show="*", width=14)
    entry_ed_u_pass.pack(side="left", padx=2)

    tk.Label(fila2_ed_usr, text="Rol:").pack(side="left", padx=(8, 2))
    combo_ed_u_rol = ttk.Combobox(
        fila2_ed_usr,
        values=["Cajero", "Administrador"],
        state="readonly",
        width=15,
    )
    combo_ed_u_rol.pack(side="left", padx=2)

    usuario_en_edicion = {"id": None}

    def limpiar_edicion_usuario():
      usuario_en_edicion["id"] = None
      lbl_ed_usr_id.config(text="ID: -")
      for campo in (
          entry_ed_u_cod,
          entry_ed_u_usr,
          entry_ed_u_nom,
          entry_ed_u_pass,
      ):
        campo.delete(0, "end")
      combo_ed_u_rol.set("")

    def cargar_usuario_seleccionado(_event=None):
      seleccion = tabla_usuarios.selection()
      if not seleccion:
        return
      valores = tabla_usuarios.item(seleccion[0], "values")
      if not valores:
        return
      usuario_en_edicion["id"] = int(valores[0])
      lbl_ed_usr_id.config(text=f"ID: {valores[0]}")

      entry_ed_u_cod.delete(0, "end")
      entry_ed_u_cod.insert(0, str(valores[1]))

      entry_ed_u_usr.delete(0, "end")
      entry_ed_u_usr.insert(0, str(valores[2]))

      entry_ed_u_nom.delete(0, "end")
      entry_ed_u_nom.insert(0, str(valores[3]))

      combo_ed_u_rol.set(str(valores[4]))
      entry_ed_u_pass.delete(0, "end")

    tabla_usuarios.bind("<<TreeviewSelect>>", cargar_usuario_seleccionado)

    def guardar_edicion_usuario():
      if usuario_en_edicion["id"] is None:
        messagebox.showwarning(
            "Editar usuario", "Selecciona primero un usuario en la tabla."
        )
        return

      id_editado = usuario_en_edicion["id"]
      cod_nuevo = entry_ed_u_cod.get().strip().upper()
      usr_nuevo = entry_ed_u_usr.get().strip()
      nom_nuevo = entry_ed_u_nom.get().strip()
      rol_nuevo = combo_ed_u_rol.get()

      ok, msg = editar_usuario(
          id_usuario=id_editado,
          codigo=cod_nuevo,
          usuario=usr_nuevo,
          rol=rol_nuevo,
          nombre_completo=nom_nuevo,
          nueva_password=entry_ed_u_pass.get(),
      )
      if ok:
        messagebox.showinfo("Usuarios", msg)
        if id_editado == int(datos["id"]):
          datos["codigo"] = cod_nuevo
          datos["usuario"] = usr_nuevo
          datos["nombre_completo"] = nom_nuevo or usr_nuevo
          datos["rol"] = rol_nuevo
          lbl_cabecera.config(
              text=(
                  f"Usuario: {datos['usuario']} ({datos['codigo']}) | Nombre:"
                  f" {datos['nombre_completo']} | Rol: {datos['rol']}"
              )
          )
        limpiar_edicion_usuario()
        cargar_usuarios()
      else:
        messagebox.showerror("Error", msg)

    tk.Button(
        fila2_ed_usr, text="Guardar cambios", command=guardar_edicion_usuario
    ).pack(side="left", padx=(8, 4))
    tk.Button(
        fila2_ed_usr, text="Limpiar", command=limpiar_edicion_usuario
    ).pack(side="left", padx=2)

    cargar_usuarios()

  actualizar_buscador_ventas()
  cargar_tabla()
  cargar_reportes()

  ventana.mainloop()


def mostrar_login():
  crear_tablas()

  ventana_login = tk.Tk()
  ventana_login.title("Iniciar sesion")
  ventana_login.geometry("310x190")

  tk.Label(ventana_login, text="Usuario o codigo:").pack(pady=(12, 2))
  entrada_usuario = tk.Entry(ventana_login)
  entrada_usuario.pack()
  entrada_usuario.focus_set()

  tk.Label(ventana_login, text="Contrasena:").pack(pady=(8, 2))
  entrada_password = tk.Entry(ventana_login, show="*")
  entrada_password.pack()

  def entrar(_event=None):
    usuario = entrada_usuario.get()
    password = entrada_password.get()

    datos = iniciar_sesion(usuario, password)
    if datos is None:
      messagebox.showerror(
          "Error",
          "Usuario/codigo o contrasena incorrectos, o cuenta inactiva.",
      )
      return

    messagebox.showinfo(
        "Bienvenido",
        f"Sesion iniciada: {datos['usuario']} ({datos['codigo']}) -"
        f" {datos['rol']}",
    )
    ventana_login.destroy()
    abrir_menu(datos)

  entrada_password.bind("<Return>", entrar)
  tk.Button(ventana_login, text="Entrar", command=entrar).pack(pady=15)

  ventana_login.mainloop()


if __name__ == "__main__":
  mostrar_login()