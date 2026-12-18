import sqlite3

# base de datos local
NOMBRE_BD = "tienda_abarrotes.db"

# conexion de bd
def conectar():
  conn = sqlite3.connect(NOMBRE_BD)
  conn.execute("PRAGMA foreign_keys = ON")
  return conn

def crear_tablas():
  conn = conectar()
  cursor = conn.cursor()

  # tabla usuarios
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE,
            usuario TEXT UNIQUE NOT NULL,
            nombre_completo TEXT NOT NULL DEFAULT '',
            password TEXT NOT NULL,
            rol TEXT NOT NULL,
            activo INTEGER NOT NULL DEFAULT 1
        )
    """)

  columnas_usr = [
      col[1] for col in cursor.execute("PRAGMA table_info(usuarios)").fetchall()
  ]
  if "codigo" not in columnas_usr:
    cursor.execute("ALTER TABLE usuarios ADD COLUMN codigo TEXT")
  if "nombre_completo" not in columnas_usr:
    cursor.execute(
        "ALTER TABLE usuarios ADD COLUMN nombre_completo TEXT NOT NULL"
        " DEFAULT ''"
    )
  if "activo" not in columnas_usr:
    cursor.execute(
        "ALTER TABLE usuarios ADD COLUMN activo INTEGER NOT NULL DEFAULT 1"
    )

  cursor.execute(
      "CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_codigo ON"
      " usuarios(codigo)"
  )

  sin_codigo = cursor.execute(
      "SELECT id, usuario FROM usuarios WHERE codigo IS NULL OR TRIM(codigo)"
      " = ''"
  ).fetchall()
  for uid, unom in sin_codigo:
    cursor.execute(
        "UPDATE usuarios SET codigo = ? WHERE id = ?",
        (f"USR-{uid:03d}", uid),
    )
    cursor.execute(
        "UPDATE usuarios SET nombre_completo = ? WHERE id = ? AND"
        " TRIM(nombre_completo) = ''",
        (unom.capitalize(), uid),
    )

  # tabla categorias
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL
        )
    """)

  # tabla proveedores
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS proveedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            telefono TEXT,
            contacto TEXT
        )
    """)

  # tabla productos
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            categoria_id INTEGER NOT NULL,
            proveedor_id INTEGER,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL,
            stock_minimo INTEGER NOT NULL,
            descripcion TEXT DEFAULT '',
            FOREIGN KEY (categoria_id) REFERENCES categorias(id),
            FOREIGN KEY (proveedor_id) REFERENCES proveedores(id)
        )
    """)

  columnas_prod = [
      col[1] for col in cursor.execute("PRAGMA table_info(productos)").fetchall()
  ]
  if "descripcion" not in columnas_prod:
    cursor.execute(
        "ALTER TABLE productos ADD COLUMN descripcion TEXT DEFAULT ''"
    )

  # tabla ventas
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            cajero_id INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            descuento REAL NOT NULL,
            total REAL NOT NULL,
            metodo_pago TEXT NOT NULL DEFAULT 'Efectivo',
            efectivo REAL NOT NULL,
            cambio REAL NOT NULL,
            FOREIGN KEY (cajero_id) REFERENCES usuarios(id)
        )
    """)

  columnas_ventas = [
      col[1] for col in cursor.execute("PRAGMA table_info(ventas)").fetchall()
  ]
  if "metodo_pago" not in columnas_ventas:
    cursor.execute(
        "ALTER TABLE ventas ADD COLUMN metodo_pago TEXT NOT NULL DEFAULT"
        " 'Efectivo'"
    )

  # tabla detalle de venta
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS detalle_venta (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            producto_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            importe REAL NOT NULL,
            FOREIGN KEY (venta_id) REFERENCES ventas(id),
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        )
    """)

  # tabla mermas
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS mermas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            motivo TEXT NOT NULL,
            fecha TEXT NOT NULL,
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        )
    """)

  columnas_mermas = [
      col[1] for col in cursor.execute("PRAGMA table_info(mermas)").fetchall()
  ]
  if "producto_id" not in columnas_mermas and "id_producto" in columnas_mermas:
    cursor.execute(
        "ALTER TABLE mermas RENAME COLUMN id_producto TO producto_id"
    )
    columnas_mermas = [
        col[1] for col in cursor.execute("PRAGMA table_info(mermas)").fetchall()
    ]
  if "fecha" not in columnas_mermas:
    cursor.execute("ALTER TABLE mermas ADD COLUMN fecha TEXT DEFAULT ''")

# bd con valores iniciales
  # usuarios iniciales
  cursor.execute("SELECT COUNT(*) FROM usuarios")
  if cursor.fetchone()[0] == 0:
    cursor.execute(
        """
            INSERT INTO usuarios (codigo, usuario, nombre_completo, password, rol, activo)
            VALUES ('USR-001', 'admin', 'Administrador General', '1234', 'Administrador', 1)
            """
    )
    cursor.execute(
        """
            INSERT INTO usuarios (codigo, usuario, nombre_completo, password, rol, activo)
            VALUES ('USR-002', 'cajero', 'Cajero Turno Matutino', '1234', 'Cajero', 1)
            """
    )

  # categorias iniciales
  cursor.execute("SELECT COUNT(*) FROM categorias")
  if cursor.fetchone()[0] == 0:
    categorias = [
        ("Abarrotes",),
        ("Bebidas",),
        ("Botanas",),
        ("Panaderia",),
        ("Lacteos",),
    ]
    cursor.executemany(
        "INSERT INTO categorias (nombre) VALUES (?)", categorias
    )

  # proveedores iniciales
  cursor.execute("SELECT COUNT(*) FROM proveedores")
  if cursor.fetchone()[0] == 0:
    proveedores = [
        ("Coca-Cola", "6677112233", "Jesus Beltran"),
        ("Sabritas", "6677223344", "Luis Gastelum"),
        ("Grupo Bimbo", "6677334455", "Carlos Felix"),
        ("Lala", "6677445566", "Ramon Quintero"),
        ("Casa Ley", "6677556677", "Autosurtido en sucursal"),
    ]
    cursor.executemany(
        "INSERT INTO proveedores (nombre, telefono, contacto) VALUES (?, ?, ?)",
        proveedores,
    )

  # productos iniciales
  cursor.execute("SELECT COUNT(*) FROM productos")
  if cursor.fetchone()[0] == 0:
    productos_ejemplo = [
        (
            "75001",
            "Frijol Mayocoba 1kg",
            1,
            5,
            36.00,
            20,
            5,
            "Bolsa de 1 kg a granel o empaque",
        ),
        (
            "75002",
            "Arroz Blanco 1kg",
            1,
            5,
            25.00,
            18,
            5,
            "Bolsa de arroz super extra 1 kg",
        ),
        (
            "75003",
            "Coca Cola 600ml",
            2,
            1,
            20.00,
            36,
            10,
            "Refresco de cola retornable/desechable 600 ml",
        ),
        (
            "75004",
            "Tonicol 600ml",
            2,
            1,
            19.00,
            30,
            10,
            "Refresco sabor vainilla tradicional 600 ml",
        ),
        (
            "75005",
            "Sabritas Originales 45g",
            3,
            2,
            18.00,
            25,
            8,
            "Papas fritas saladas bolsa 45 g",
        ),
        (
            "75006",
            "Doritos Nacho 62g",
            3,
            2,
            19.00,
            20,
            8,
            "Totopos sabor queso nacho bolsa 62 g",
        ),
        (
            "75007",
            "Pan Blanco Grande",
            4,
            3,
            46.00,
            12,
            4,
            "Pan de caja blanco rebanado",
        ),
        (
            "75008",
            "Leche Entera 1L",
            5,
            4,
            29.00,
            4,
            6,
            "Leche pasteurizada entera envase 1 litro",
        ),
    ]
    cursor.executemany(
        """
            INSERT INTO productos (
                codigo, nombre, categoria_id, proveedor_id,
                precio, stock, stock_minimo, descripcion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
        productos_ejemplo,
    )

  conn.commit()
  conn.close()