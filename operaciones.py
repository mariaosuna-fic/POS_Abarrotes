from conexion import conectar, crear_tablas


def iniciar_sesion(usuario, password):
  crear_tablas()
  usuario = usuario.strip()
  password = password.strip()

  if not usuario or not password:
    return None

  conn = conectar()
  cursor = conn.cursor()
  cursor.execute(
      """
        SELECT id, usuario, rol
        FROM usuarios
        WHERE usuario = ? AND password = ?
        """,
      (usuario, password),
  )
  fila = cursor.fetchone()
  conn.close()

  if not fila:
    return None

  return {"id": fila[0], "usuario": fila[1], "rol": fila[2]}