from datetime import datetime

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


def listar_productos():
    crear_tablas()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.codigo, p.nombre, c.nombre, pr.nombre, p.precio, p.stock, p.stock_minimo
        FROM productos p
        LEFT JOIN categorias c ON p.categoria_id = c.id
        LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
        ORDER BY p.nombre
    """)
    filas = cursor.fetchall()
    conn.close()
    return filas


def agregar_producto(
    codigo, nombre, categoria_id, proveedor_id, precio, stock, stock_minimo=5
):
    crear_tablas()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO productos (codigo, nombre, categoria_id, proveedor_id, precio, stock, stock_minimo)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            codigo.strip(),
            nombre.strip(),
            categoria_id,
            proveedor_id,
            precio,
            stock,
            stock_minimo,
        ),
    )
    conn.commit()
    conn.close()


def registrar_merma(id_producto, cantidad, motivo):
    crear_tablas()
    if cantidad <= 0:
        return False, "La cantidad debe ser mayor a cero."

    conn = conectar()
    cursor = conn.cursor()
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
    cursor.execute(
        "UPDATE productos SET stock = ? WHERE id = ?",
        (nuevo_stock, id_producto),
    )
    cursor.execute(
        "INSERT INTO mermas (id_producto, cantidad, motivo) VALUES (?, ?, ?)",
        (id_producto, cantidad, motivo.strip() or "Merma"),
    )
    conn.commit()
    conn.close()
    return True, f"Merma registrada para {nombre_prod}. Stock actual: {nuevo_stock}"


def registrar_venta(cajero_id, items, descuento=0.0, efectivo=None):
    crear_tablas()
    if not items:
        return False, "No hay productos en la venta."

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
                return False, "La cantidad debe ser mayor a cero."

            cursor.execute(
                "SELECT nombre, precio, stock FROM productos WHERE id = ?",
                (producto_id,),
            )
            fila = cursor.fetchone()
            if not fila:
                conn.rollback()
                conn.close()
                return False, f"Producto ID {producto_id} no encontrado."

            nombre_prod, precio_unit, stock_actual = fila
            if cantidad > stock_actual:
                conn.rollback()
                conn.close()
                return (
                    False,
                    f"Stock insuficiente para {nombre_prod} ({stock_actual} disp.).",
                )

            importe = round(float(precio_unit) * cantidad, 2)
            subtotal = round(subtotal + importe, 2)
            detalles.append((producto_id, cantidad, float(precio_unit), importe))

        descuento = max(0.0, float(descuento or 0.0))
        total = round(max(0.0, subtotal - descuento), 2)
        monto_efectivo = total if efectivo is None else float(efectivo)
        if monto_efectivo < total:
            conn.rollback()
            conn.close()
            return False, f"Efectivo insuficiente (Total: ${total:.2f})."

        cambio = round(monto_efectivo - total, 2)
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            """
            INSERT INTO ventas (fecha, cajero_id, subtotal, descuento, total, efectivo, cambio)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (fecha_actual, cajero_id, subtotal, descuento, total, monto_efectivo, cambio),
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
        return (
            True,
            f"Venta #{venta_id} registrada. Total: ${total:.2f} | Cambio: ${cambio:.2f}",
        )
    except Exception as e:
        conn.rollback()
        conn.close()
        return False, f"Error al registrar venta: {e}"


def listar_ventas():
    crear_tablas()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.id, v.fecha, u.usuario, v.subtotal, v.descuento, v.total, v.efectivo, v.cambio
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
        SELECT m.id, p.nombre, m.cantidad, m.motivo
        FROM mermas m
        LEFT JOIN productos p ON m.id_producto = p.id
        ORDER BY m.id DESC
    """)
    filas = cursor.fetchall()
    conn.close()
    return filas