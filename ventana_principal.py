import tkinter as tk
from tkinter import messagebox, ttk

from conexion import crear_tablas
from operaciones import iniciar_sesion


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
  ventana.geometry("650x400")

  tk.Label(
      ventana,
      text=f"Usuario: {datos['usuario']} | Rol: {datos['rol']}",
      font=("Arial", 10, "bold"),
  ).pack(pady=8)

  pestanas = ttk.Notebook(ventana)
  pestanas.pack(fill="both", expand=True, padx=10, pady=10)

  tab_inicio = ttk.Frame(pestanas)
  pestanas.add(tab_inicio, text="Inicio")

  tk.Label(
      tab_inicio, text="Sistema de Punto de Venta - Abarrotes", font=("Arial", 12)
  ).pack(pady=15)
  tk.Label(
      tab_inicio,
      text="Aqui iran los modulos de inventario, mermas, ventas y reportes.",
  ).pack()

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