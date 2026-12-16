from datetime import datetime
from pathlib import Path

from conexion import conectar, crear_tablas

CARPETA_TICKETS = Path("tickets")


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


def listar_categorias():
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute("SELECT id, nombre FROM categorias ORDER BY nombre")
  filas = cursor.fetchall()
  conn.close()
  return filas


def listar_proveedores():
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute("SELECT id, nombre FROM proveedores ORDER BY nombre")
  filas = cursor.fetchall()
  conn.close()
  return filas


def listar_productos(filtro=""):
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  termino = f"%{filtro.strip()}%"
  if filtro.strip():
    cursor.execute(
        """
            SELECT p.id, p.codigo, p.nombre, c.nombre, pr.nombre,
                   p.precio, p.stock, p.stock_minimo, COALESCE(p.descripcion, '')
            FROM productos p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
            WHERE p.codigo LIKE ? OR p.nombre LIKE ? OR COALESCE(p.descripcion, '') LIKE ?
            ORDER BY p.nombre
            """,
        (termino, termino, termino),
    )
  else:
    cursor.execute("""
            SELECT p.id, p.codigo, p.nombre, c.nombre, pr.nombre,
                   p.precio, p.stock, p.stock_minimo, COALESCE(p.descripcion, '')
            FROM productos p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
            ORDER BY p.nombre
        """)
  filas = cursor.fetchall()
  conn.close()
  return filas


def obtener_producto(id_producto):
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute(
      """
        SELECT id, codigo, nombre, categoria_id, proveedor_id,
               precio, stock, stock_minimo, COALESCE(descripcion, '')
        FROM productos
        WHERE id = ?
        """,
      (id_producto,),
  )
  fila = cursor.fetchone()
  conn.close()
  if not fila:
    return None
  return {
      "id": fila[0],
      "codigo": fila[1],
      "nombre": fila[2],
      "categoria_id": fila[3],
      "proveedor_id": fila[4],
      "precio": fila[5],
      "stock": fila[6],
      "stock_minimo": fila[7],
      "descripcion": fila[8],
  }


def agregar_producto(
    codigo,
    nombre,
    categoria_id,
    proveedor_id,
    precio,
    stock,
    stock_minimo=5,
    descripcion="",
):
  crear_tablas()
  if not codigo or not codigo.strip():
    return False, "El codigo es obligatorio."
  if not nombre or not nombre.strip():
    return False, "El nombre es obligatorio."
  if float(precio) < 0:
    return False, "El precio no puede ser negativo."
  if int(stock) < 0 or int(stock_minimo) < 0:
    return False, "El stock y el stock minimo no pueden ser negativos."

  conn = conectar()
  cursor = conn.cursor()
  try:
    cursor.execute(
        """
            INSERT INTO productos (
                codigo, nombre, categoria_id, proveedor_id,
                precio, stock, stock_minimo, descripcion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
        (
            codigo.strip(),
            nombre.strip(),
            categoria_id,
            proveedor_id,
            round(float(precio), 2),
            int(stock),
            int(stock_minimo),
            (descripcion or "").strip(),
        ),
    )
    conn.commit()
    conn.close()
    return True, "Producto agregado correctamente."
  except Exception as e:
    conn.rollback()
    conn.close()
    return False, f"No se pudo agregar el producto: {e}"


def editar_producto(
    id_producto,
    codigo,
    nombre,
    categoria_id,
    proveedor_id,
    precio,
    stock,
    stock_minimo,
    descripcion="",
):
  crear_tablas()
  if not codigo or not codigo.strip():
    return False, "El codigo es obligatorio."
  if not nombre or not nombre.strip():
    return False, "El nombre es obligatorio."
  if float(precio) < 0:
    return False, "El precio no puede ser negativo."
  if int(stock) < 0 or int(stock_minimo) < 0:
    return False, "El stock y el stock minimo no pueden ser negativos."

  conn = conectar()
  cursor = conn.cursor()
  try:
    cursor.execute("SELECT id FROM productos WHERE id = ?", (id_producto,))
    if not cursor.fetchone():
      conn.close()
      return False, "Producto no encontrado."

    cursor.execute(
        """
            UPDATE productos
            SET codigo = ?,
                nombre = ?,
                categoria_id = ?,
                proveedor_id = ?,
                precio = ?,
                stock = ?,
                stock_minimo = ?,
                descripcion = ?
            WHERE id = ?
            """,
        (
            codigo.strip(),
            nombre.strip(),
            categoria_id,
            proveedor_id,
            round(float(precio), 2),
            int(stock),
            int(stock_minimo),
            (descripcion or "").strip(),
            id_producto,
        ),
    )
    conn.commit()
    conn.close()
    return True, f"Producto #{id_producto} actualizado."
  except Exception as e:
    conn.rollback()
    conn.close()
    return False, f"No se pudo actualizar el producto: {e}"


def registrar_merma(id_producto, cantidad, motivo):
  crear_tablas()
  if cantidad <= 0:
    return False, "La cantidad debe ser mayor a cero."

  conn = conectar()
  cursor = conn.cursor()
  try:
    cursor.execute(
        "SELECT stock, nombre FROM productos WHERE id = ?", (id_producto,)
    )
    fila = cursor.fetchone()
    if not fila:
      conn.close()
      return False, "Producto no encontrado."

    stock_actual, nombre_prod = fila
    if cantidad > stock_actual:
      conn.close()
      return False, f"Stock insuficiente ({stock_actual} disponibles)."

    nuevo_stock = stock_actual - cantidad
    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "UPDATE productos SET stock = ? WHERE id = ?",
        (nuevo_stock, id_producto),
    )
    cursor.execute(
        """
            INSERT INTO mermas (producto_id, cantidad, motivo, fecha)
            VALUES (?, ?, ?, ?)
            """,
        (id_producto, cantidad, (motivo or "").strip() or "Merma", fecha_actual),
    )
    conn.commit()
    conn.close()
    return (
        True,
        f"Merma registrada para {nombre_prod}. Stock actual: {nuevo_stock}",
    )
  except Exception as e:
    conn.rollback()
    conn.close()
    return False, f"Error al registrar merma: {e}"


def registrar_venta(
    cajero_id, items, descuento=0.0, efectivo=None, metodo_pago="Efectivo"
):
  crear_tablas()
  if not items:
    return False, "No hay productos en la venta.", None

  metodo = (metodo_pago or "Efectivo").strip()
  if metodo not in ("Efectivo", "Tarjeta"):
    return False, "Metodo de pago no valido (usa Efectivo o Tarjeta).", None

  conn = conectar()
  cursor = conn.cursor()
  try:
    subtotal = 0.0
    detalles = []

    for item in items:
      producto_id = item["producto_id"]
      cantidad = int(item["cantidad"])
      if cantidad <= 0:
        conn.rollback()
        conn.close()
        return False, "La cantidad debe ser mayor a cero.", None

      cursor.execute(
          "SELECT nombre, precio, stock FROM productos WHERE id = ?",
          (producto_id,),
      )
      fila = cursor.fetchone()
      if not fila:
        conn.rollback()
        conn.close()
        return False, f"Producto ID {producto_id} no encontrado.", None

      nombre_prod, precio_unit, stock_actual = fila
      if cantidad > stock_actual:
        conn.rollback()
        conn.close()
        return (
            False,
            f"Stock insuficiente para {nombre_prod} ({stock_actual} disp.).",
            None,
        )

      precio_red = round(float(precio_unit), 2)
      importe = round(precio_red * cantidad, 2)
      subtotal = round(subtotal + importe, 2)
      detalles.append((producto_id, cantidad, precio_red, importe))

    descuento_red = round(max(0.0, float(descuento or 0.0)), 2)
    total = round(max(0.0, subtotal - descuento_red), 2)

    if metodo == "Tarjeta":
      monto_efectivo = total
      cambio = 0.0
    else:
      monto_efectivo = round(
          total if efectivo is None else float(efectivo), 2
      )
      if monto_efectivo < total:
        conn.rollback()
        conn.close()
        return False, f"Efectivo insuficiente (Total: ${total:.2f}).", None
      cambio = round(monto_efectivo - total, 2)

    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        """
            INSERT INTO ventas (
                fecha, cajero_id, subtotal, descuento, total,
                metodo_pago, efectivo, cambio
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
        (
            fecha_actual,
            cajero_id,
            subtotal,
            descuento_red,
            total,
            metodo,
            monto_efectivo,
            cambio,
        ),
    )
    venta_id = cursor.lastrowid

    for producto_id, cantidad, precio_unit, importe in detalles:
      cursor.execute(
          """
                INSERT INTO detalle_venta (venta_id, producto_id, cantidad, precio_unitario, importe)
                VALUES (?, ?, ?, ?, ?)
                """,
          (venta_id, producto_id, cantidad, precio_unit, importe),
      )
      cursor.execute(
          "UPDATE productos SET stock = stock - ? WHERE id = ?",
          (cantidad, producto_id),
      )

    conn.commit()
    conn.close()

    generar_archivo_ticket(venta_id)

    if metodo == "Tarjeta":
      return (
          True,
          f"Venta #{venta_id} registrada con Tarjeta. Total: ${total:.2f}",
          venta_id,
      )
    return (
        True,
        (
            f"Venta #{venta_id} registrada en Efectivo. Total: ${total:.2f} |"
            f" Cambio: ${cambio:.2f}"
        ),
        venta_id,
    )
  except Exception as e:
    conn.rollback()
    conn.close()
    return False, f"Error al registrar venta: {e}", None


def construir_texto_ticket(venta_id):
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()

  cursor.execute(
      """
        SELECT v.id, v.fecha, COALESCE(u.usuario, 'cajero'),
               v.subtotal, v.descuento, v.total,
               COALESCE(v.metodo_pago, 'Efectivo'), v.efectivo, v.cambio
        FROM ventas v
        LEFT JOIN usuarios u ON v.cajero_id = u.id
        WHERE v.id = ?
        """,
      (venta_id,),
  )
  venta = cursor.fetchone()
  if not venta:
    conn.close()
    return None

  cursor.execute(
      """
        SELECT COALESCE(p.nombre, 'Producto'), d.cantidad, d.precio_unitario, d.importe
        FROM detalle_venta d
        LEFT JOIN productos p ON d.producto_id = p.id
        WHERE d.venta_id = ?
        ORDER BY d.id ASC
        """,
      (venta_id,),
  )
  detalles = cursor.fetchall()
  conn.close()

  _, fecha, cajero, subtotal, descuento, total, metodo, pagado, cambio = venta

  lineas = [
      "========================================",
      "            POS ABARROTES               ",
      "       Culiacan, Sinaloa, Mexico        ",
      "========================================",
      f"Folio venta : #{venta_id}",
      f"Fecha       : {fecha}",
      f"Atendio     : {cajero}",
      "----------------------------------------",
      "PRODUCTO            CANT  PRECIO   IMP",
      "----------------------------------------",
  ]

  for nombre, cant, precio_u, imp in detalles:
    nombre_corto = str(nombre)[:18].ljust(18)
    lineas.append(
        f"{nombre_corto} {str(cant).rjust(4)} "
        f"{f'{float(precio_u):.2f}'.rjust(7)} "
        f"{f'{float(imp):.2f}'.rjust(7)}"
    )

  lineas.extend([
      "----------------------------------------",
      f"Subtotal    : ${float(subtotal):>8.2f}",
      f"Descuento   : ${float(descuento):>8.2f}",
      f"TOTAL       : ${float(total):>8.2f}",
      f"Metodo pago : {metodo}",
      f"Pagado      : ${float(pagado):>8.2f}",
      f"Cambio      : ${float(cambio):>8.2f}",
      "========================================",
      "       Gracias por su compra!           ",
      "========================================",
  ])

  return "\n".join(lineas)


def generar_archivo_ticket(venta_id):
  texto = construir_texto_ticket(venta_id)
  if texto is None:
    return None
  CARPETA_TICKETS.mkdir(parents=True, exist_ok=True)
  ruta = CARPETA_TICKETS / f"ticket_venta_{venta_id}.txt"
  ruta.write_text(texto, encoding="utf-8")
  return str(ruta)


def listar_ventas():
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute("""
        SELECT v.id, v.fecha, u.usuario, v.subtotal, v.descuento, v.total,
               COALESCE(v.metodo_pago, 'Efectivo'), v.efectivo, v.cambio
        FROM ventas v
        LEFT JOIN usuarios u ON v.cajero_id = u.id
        ORDER BY v.id DESC
    """)
  filas = cursor.fetchall()
  conn.close()
  return filas


def listar_mermas():
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute("""
        SELECT m.id, p.nombre, m.cantidad, m.motivo, m.fecha
        FROM mermas m
        LEFT JOIN productos p ON m.producto_id = p.id
        ORDER BY m.id DESC
    """)
  filas = cursor.fetchall()
  conn.close()
  return filas


def reporte_ventas_resumen():
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute("""
        SELECT COUNT(*),
               COALESCE(SUM(subtotal), 0.0),
               COALESCE(SUM(descuento), 0.0),
               COALESCE(SUM(total), 0.0)
        FROM ventas
    """)
  fila = cursor.fetchone()
  conn.close()
  return {
      "total_ventas": fila[0],
      "subtotal": round(float(fila[1]), 2),
      "descuentos": round(float(fila[2]), 2),
      "ingresos_totales": round(float(fila[3]), 2),
  }


def reporte_productos_bajo_stock():
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute("""
        SELECT p.id, p.codigo, p.nombre, c.nombre, pr.nombre,
               p.stock, p.stock_minimo, COALESCE(p.descripcion, '')
        FROM productos p
        LEFT JOIN categorias c ON p.categoria_id = c.id
        LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
        WHERE p.stock <= p.stock_minimo
        ORDER BY p.stock ASC, p.nombre ASC
    """)
  filas = cursor.fetchall()
  conn.close()
  return filas


def reporte_mermas_resumen():
  crear_tablas()
  conn = conectar()
  cursor = conn.cursor()
  cursor.execute("""
        SELECT COUNT(*), COALESCE(SUM(cantidad), 0)
        FROM mermas
    """)
  fila = cursor.fetchone()
  conn.close()
  return {
      "total_registros": fila[0],
      "unidades_mermadas": int(fila[1]),
  }