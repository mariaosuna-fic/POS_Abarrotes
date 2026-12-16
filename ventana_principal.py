import tkinter as tk
from tkinter import messagebox, ttk

from conexion import crear_tablas
from operaciones import (
    agregar_producto,
    iniciar_sesion,
    listar_productos,
    registrar_merma,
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
  ventana.geometry("760x480")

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
      text="Aqui iran los modulos de inventario, mermas, ventas y reportes.",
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