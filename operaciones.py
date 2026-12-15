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