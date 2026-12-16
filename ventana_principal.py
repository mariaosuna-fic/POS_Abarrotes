import tkinter as tk
from tkinter import messagebox, ttk

from conexion import crear_tablas
from operaciones import (
    agregar_producto,
    iniciar_sesion,
    listar_mermas,
    listar_productos,
    listar_ventas,
    registrar_merma,
    registrar_venta,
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
  ventana.geometry("820x520")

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
      text="Modulos activos: Inventario, Mermas, Ventas y Reportes.",
  ).pack()

  # Pestaña Inventario y Mermas (Carlos)
  tab_inv = ttk.Frame(pestanas)
  pestanas.add(tab_inv, text="Inventario y Mermas")

  tabla = ttk.Treeview(
      tab_inv,
      columns=("id", "codigo", "nombre", "cat", "prov", "precio", "stock", "min"),
      show="headings",
      height=9,
  )
  for col, texto, ancho in [
      ("id", "ID", 40),
      ("codigo", "Codigo", 85),
      ("nombre", "Producto", 170),
      ("cat", "Categoria", 100),
      ("prov", "Proveedor", 100),
      ("precio", "Precio", 70),
      ("stock", "Stock", 60),
      ("min", "Min", 50),
  ]:
    tabla.heading(col, text=texto)
    tabla.column(col, width=ancho)
  tabla.pack(fill="both", expand=True, padx=8, pady=6)

  def cargar_tabla():
    for item in tabla.get_children():
      tabla.delete(item)
    for fila in listar_productos():
      tabla.insert("", "end", values=fila)

  cargar_tabla()

  # Formulario sencillo para agregar producto
  marco_alta = ttk.LabelFrame(tab_inv, text="Nuevo producto")
  marco_alta.pack(fill="x", padx=8, pady=4)

  tk.Label(marco_alta, text="Codigo:").pack(side="left", padx=(4, 2))
  entry_cod = tk.Entry(marco_alta, width=10)
  entry_cod.pack(side="left", padx=2)

  tk.Label(marco_alta, text="Nombre:").pack(side="left", padx=(6, 2))
  entry_nom = tk.Entry(marco_alta, width=18)
  entry_nom.pack(side="left", padx=2)

  tk.Label(marco_alta, text="Precio:").pack(side="left", padx=(6, 2))
  entry_pre = tk.Entry(marco_alta, width=7)
  entry_pre.pack(side="left", padx=2)

  tk.Label(marco_alta, text="Stock:").pack(side="left", padx=(6, 2))
  entry_stk = tk.Entry(marco_alta, width=6)
  entry_stk.pack(side="left", padx=2)

  def guardar_producto():
    try:
      precio = float(entry_pre.get())
      stock = int(entry_stk.get())
    except ValueError:
      messagebox.showerror("Error", "Precio y stock deben ser numeros.")
      return

    if not entry_cod.get().strip() or not entry_nom.get().strip():
      messagebox.showerror("Error", "Captura codigo y nombre.")
      return

    try:
      agregar_producto(
          entry_cod.get(),
          entry_nom.get(),
          categoria_id=1,
          proveedor_id=1,
          precio=precio,
          stock=stock,
      )
      messagebox.showinfo("Inventario", "Producto agregado.")
      entry_cod.delete(0, "end")
      entry_nom.delete(0, "end")
      entry_pre.delete(0, "end")
      entry_stk.delete(0, "end")
      cargar_tabla()
    except Exception as e:
      messagebox.showerror("Error", f"No se pudo agregar: {e}")

  tk.Button(marco_alta, text="Agregar", command=guardar_producto).pack(
      side="left", padx=6
  )

  # Formulario sencillo para registrar merma
  marco_merma = ttk.LabelFrame(tab_inv, text="Registrar merma")
  marco_merma.pack(fill="x", padx=8, pady=4)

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
    else:
      messagebox.showerror("Merma", msg)

  tk.Button(marco_merma, text="Registrar merma", command=guardar_merma).pack(
      side="left", padx=6
  )

  # Pestaña Ventas (María)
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

  # Pestaña Reportes (María)
  tab_rep = ttk.Frame(pestanas)
  pestanas.add(tab_rep, text="Reportes")

  tk.Label(tab_rep, text="Ventas registradas", font=("Arial", 10, "bold")).pack(
      anchor="w", padx=10, pady=(8, 2)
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
      height=6,
  )
  for col, texto, ancho in [
      ("id", "ID", 40),
      ("fecha", "Fecha", 130),
      ("cajero", "Cajero", 85),
      ("subtotal", "Subtotal", 75),
      ("descuento", "Desc.", 65),
      ("total", "Total", 75),
      ("efectivo", "Efectivo", 75),
      ("cambio", "Cambio", 75),
  ]:
    tabla_ventas.heading(col, text=texto)
    tabla_ventas.column(col, width=ancho)
  tabla_ventas.pack(fill="x", padx=10, pady=4)

  tk.Label(tab_rep, text="Mermas registradas", font=("Arial", 10, "bold")).pack(
      anchor="w", padx=10, pady=(8, 2)
  )
  tabla_mermas = ttk.Treeview(
      tab_rep,
      columns=("id", "producto", "cantidad", "motivo"),
      show="headings",
      height=5,
  )
  for col, texto, ancho in [
      ("id", "ID", 40),
      ("producto", "Producto", 200),
      ("cantidad", "Cantidad", 80),
      ("motivo", "Motivo", 220),
  ]:
    tabla_mermas.heading(col, text=texto)
    tabla_mermas.column(col, width=ancho)
  tabla_mermas.pack(fill="x", padx=10, pady=4)

  def cargar_reportes():
    for item in tabla_ventas.get_children():
      tabla_ventas.delete(item)
    for fila in listar_ventas():
      tabla_ventas.insert("", "end", values=fila)

    for item in tabla_mermas.get_children():
      tabla_mermas.delete(item)
    for fila in listar_mermas():
      tabla_mermas.insert("", "end", values=fila)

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