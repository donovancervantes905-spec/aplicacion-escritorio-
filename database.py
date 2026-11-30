import sqlite3
import hashlib
from datetime import datetime, timedelta

DB_NAME = "biblioteca.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Tabla: usuarios_sistema
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios_sistema (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL,
            activo INTEGER DEFAULT 1
        )
    """)

    # 2. Tabla: libros
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS libros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isbn TEXT UNIQUE NOT NULL,
            titulo TEXT NOT NULL,
            autor TEXT NOT NULL,
            categoria TEXT NOT NULL,
            anio INTEGER NOT NULL,
            stock_total INTEGER NOT NULL,
            stock_disponible INTEGER NOT NULL,
            activo INTEGER DEFAULT 1
        )
    """)

    # 3. Tabla: lectores
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lectores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folio TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            correo TEXT UNIQUE NOT NULL,
            telefono TEXT NOT NULL,
            tipo TEXT NOT NULL CHECK(tipo IN ('alumno', 'docente', 'externo')),
            activo INTEGER DEFAULT 1
        )
    """)

    # 4. Tabla: prestamos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prestamos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lector_id INTEGER NOT NULL,
            libro_id INTEGER NOT NULL,
            fecha_prestamo TEXT NOT NULL,
            fecha_vencimiento TEXT NOT NULL,
            fecha_devolucion TEXT,
            estado TEXT NOT NULL CHECK(estado IN ('activo', 'devuelto')),
            FOREIGN KEY (lector_id) REFERENCES lectores (id),
            FOREIGN KEY (libro_id) REFERENCES libros (id)
        )
    """)

    # Usuario administrador por defecto
    cursor.execute("SELECT id FROM usuarios_sistema WHERE username = ?", ("admin",))
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO usuarios_sistema (username, password_hash, rol, activo)
            VALUES (?, ?, ?, 1)
        """, ("admin", hash_password("admin123"), "administrador"))

    conn.commit()
    conn.close()

# --- Funciones de Usuarios y Autenticación ---
def verificar_login(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, username, rol, activo 
        FROM usuarios_sistema 
        WHERE username = ? AND password_hash = ?
    """, (username, hash_password(password)))
    user = cursor.fetchone()
    conn.close()
    if user and user[3] == 1:
        return {"id": user[0], "username": user[1], "rol": user[2]}
    return None

# --- Gestión de Libros ---
def listar_libros(filtro=""):
    conn = get_connection()
    cursor = conn.cursor()
    if filtro:
        query = """
            SELECT id, isbn, titulo, autor, categoria, anio, stock_total, stock_disponible, activo
            FROM libros
            WHERE isbn LIKE ? OR titulo LIKE ? OR autor LIKE ?
            ORDER BY id DESC
        """
        wildcard = f"%{filtro}%"
        cursor.execute(query, (wildcard, wildcard, wildcard))
    else:
        cursor.execute("""
            SELECT id, isbn, titulo, autor, categoria, anio, stock_total, stock_disponible, activo
            FROM libros
            ORDER BY id DESC
        """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def registrar_libro(isbn, titulo, autor, categoria, anio, stock):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO libros (isbn, titulo, autor, categoria, anio, stock_total, stock_disponible, activo)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1)
        """, (isbn.strip(), titulo.strip(), autor.strip(), categoria.strip(), int(anio), int(stock), int(stock)))
        conn.commit()
        return True, "Libro registrado exitosamente."
    except sqlite3.IntegrityError:
        return False, "Error: El ISBN ya existe en el sistema."
    except Exception as e:
        return False, f"Error al registrar: {str(e)}"
    finally:
        conn.close()

def actualizar_libro(libro_id, isbn, titulo, autor, categoria, anio, stock_total):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT stock_total, stock_disponible FROM libros WHERE id = ?", (libro_id,))
        row = cursor.fetchone()
        if not row:
            return False, "Libro no encontrado."
        
        st_anterior, st_disp = row
        diferencia = int(stock_total) - st_anterior
        nuevo_disp = st_disp + diferencia
        if nuevo_disp < 0:
            return False, "Error: El nuevo stock total es menor a la cantidad de copias prestadas actualmente."

        cursor.execute("""
            UPDATE libros
            SET isbn = ?, titulo = ?, autor = ?, categoria = ?, anio = ?, stock_total = ?, stock_disponible = ?
            WHERE id = ?
        """, (isbn.strip(), titulo.strip(), autor.strip(), categoria.strip(), int(anio), int(stock_total), nuevo_disp, libro_id))
        conn.commit()
        return True, "Libro actualizado exitosamente."
    except sqlite3.IntegrityError:
        return False, "Error: Ya existe otro libro con ese ISBN."
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def eliminar_o_desactivar_libro(libro_id):
    conn = get_connection()
    cursor = conn.cursor()
    # Regla: No borrar libro con préstamo activo; desactivar
    cursor.execute("""
        SELECT COUNT(*) FROM prestamos WHERE libro_id = ? AND estado = 'activo'
    """, (libro_id,))
    prestamos_activos = cursor.fetchone()[0]

    if prestamos_activos > 0:
        cursor.execute("UPDATE libros SET activo = 0 WHERE id = ?", (libro_id,))
        conn.commit()
        conn.close()
        return False, f"El libro tiene {prestamos_activos} préstamo(s) activo(s). No se puede borrar, por lo que fue DESACTIVADO."
    else:
        cursor.execute("DELETE FROM libros WHERE id = ?", (libro_id,))
        conn.commit()
        conn.close()
        return True, "Libro eliminado correctamente."

def toggle_activo_libro(libro_id, nuevo_estado):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE libros SET activo = ? WHERE id = ?", (nuevo_estado, libro_id))
    conn.commit()
    conn.close()
    return True, "Estado del libro modificado."

# --- Gestión de Lectores ---
def listar_lectores(filtro=""):
    conn = get_connection()
    cursor = conn.cursor()
    if filtro:
        query = """
            SELECT id, folio, nombre, correo, telefono, tipo, activo
            FROM lectores
            WHERE folio LIKE ? OR nombre LIKE ? OR correo LIKE ?
            ORDER BY id DESC
        """
        wildcard = f"%{filtro}%"
        cursor.execute(query, (wildcard, wildcard, wildcard))
    else:
        cursor.execute("""
            SELECT id, folio, nombre, correo, telefono, tipo, activo
            FROM lectores
            ORDER BY id DESC
        """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def registrar_lector(folio, nombre, correo, telefono, tipo):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO lectores (folio, nombre, correo, telefono, tipo, activo)
            VALUES (?, ?, ?, ?, ?, 1)
        """, (folio.strip(), nombre.strip(), correo.strip(), telefono.strip(), tipo.lower()))
        conn.commit()
        return True, "Lector registrado correctamente."
    except sqlite3.IntegrityError as e:
        if "folio" in str(e).lower():
            return False, "Error: El folio ya está registrado."
        if "correo" in str(e).lower():
            return False, "Error: El correo electrónico ya está registrado."
        return False, "Error: Registro duplicado."
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def actualizar_lector(lector_id, folio, nombre, correo, telefono, tipo):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE lectores
            SET folio = ?, nombre = ?, correo = ?, telefono = ?, tipo = ?
            WHERE id = ?
        """, (folio.strip(), nombre.strip(), correo.strip(), telefono.strip(), tipo.lower(), lector_id))
        conn.commit()
        return True, "Lector actualizado correctamente."
    except sqlite3.IntegrityError:
        return False, "Error: Folio o Correo ya en uso por otro lector."
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def eliminar_o_desactivar_lector(lector_id):
    conn = get_connection()
    cursor = conn.cursor()
    # Regla: No borrar lector con préstamo activo; desactivar
    cursor.execute("""
        SELECT COUNT(*) FROM prestamos WHERE lector_id = ? AND estado = 'activo'
    """, (lector_id,))
    prestamos_activos = cursor.fetchone()[0]

    if prestamos_activos > 0:
        cursor.execute("UPDATE lectores SET activo = 0 WHERE id = ?", (lector_id,))
        conn.commit()
        conn.close()
        return False, f"El lector tiene {prestamos_activos} préstamo(s) activo(s). No se puede borrar, por lo que fue DESACTIVADO."
    else:
        cursor.execute("DELETE FROM lectores WHERE id = ?", (lector_id,))
        conn.commit()
        conn.close()
        return True, "Lector eliminado correctamente."

def toggle_activo_lector(lector_id, nuevo_estado):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE lectores SET activo = ? WHERE id = ?", (nuevo_estado, lector_id))
    conn.commit()
    conn.close()
    return True, "Estado del lector modificado."

# --- Gestión de Préstamos y Reglas de Negocio ---
def registrar_prestamo(lector_id, libro_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # 1. Validar lector: debe existir y estar activo
        cursor.execute("SELECT activo, nombre FROM lectores WHERE id = ?", (lector_id,))
        lector = cursor.fetchone()
        if not lector:
            return False, "El lector seleccionado no existe."
        if lector[0] == 0:
            return False, "Regla violada: No se puede prestar a un lector inactivo."

        # 2. Validar libro: debe existir, estar activo y tener stock_disponible > 0
        cursor.execute("SELECT activo, stock_disponible, titulo FROM libros WHERE id = ?", (libro_id,))
        libro = cursor.fetchone()
        if not libro:
            return False, "El libro seleccionado no existe."
        if libro[0] == 0:
            return False, "Regla violada: El libro se encuentra inactivo en el catálogo."
        if libro[1] <= 0:
            return False, "Regla violada: No hay stock disponible para este libro."

        # 3. Regla: Un lector no puede tener dos préstamos activos del mismo libro
        cursor.execute("""
            SELECT id FROM prestamos 
            WHERE lector_id = ? AND libro_id = ? AND estado = 'activo'
        """, (lector_id, libro_id))
        if cursor.fetchone():
            return False, "Regla violada: El lector ya tiene un préstamo activo de este mismo libro."

        # 4. Registrar préstamo (vence en 7 días, descuenta 1 de stock)
        hoy = datetime.now()
        fecha_prestamo = hoy.strftime("%Y-%m-%d")
        fecha_vencimiento = (hoy + timedelta(days=7)).strftime("%Y-%m-%d")

        cursor.execute("""
            INSERT INTO prestamos (lector_id, libro_id, fecha_prestamo, fecha_vencimiento, estado)
            VALUES (?, ?, ?, ?, 'activo')
        """, (lector_id, libro_id, fecha_prestamo, fecha_vencimiento))

        # Descontar 1 al stock disponible
        cursor.execute("""
            UPDATE libros 
            SET stock_disponible = stock_disponible - 1 
            WHERE id = ?
        """, (libro_id,))

        conn.commit()
        return True, f"Préstamo registrado exitosamente. Vence el {fecha_vencimiento}."
    except Exception as e:
        conn.rollback()
        return False, f"Error al procesar préstamo: {str(e)}"
    finally:
        conn.close()

def registrar_devolucion(prestamo_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT libro_id, estado FROM prestamos WHERE id = ?
        """, (prestamo_id,))
        prestamo = cursor.fetchone()
        if not prestamo:
            return False, "El préstamo no existe."
        if prestamo[1] == 'devuelto':
            return False, "Este préstamo ya fue devuelto con anterioridad."

        libro_id = prestamo[0]
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")

        # Marcar préstamo como devuelto
        cursor.execute("""
            UPDATE prestamos
            SET estado = 'devuelto', fecha_devolucion = ?
            WHERE id = ?
        """, (fecha_hoy, prestamo_id))

        # Cierre: Devolución: suma 1 al stock disponible (sin pasar el total)
        cursor.execute("""
            UPDATE libros
            SET stock_disponible = MIN(stock_total, stock_disponible + 1)
            WHERE id = ?
        """, (libro_id,))

        conn.commit()
        return True, "Devolución registrada exitosamente. El stock disponible fue actualizado."
    except Exception as e:
        conn.rollback()
        return False, f"Error al procesar devolución: {str(e)}"
    finally:
        conn.close()

# --- Consultas con JOIN Obligatorio y Reportes ---
def listar_prestamos(solo_activos=False):
    """
    JOIN OBLIGATORIO: préstamo + nombre del lector + título del libro
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT 
            p.id,
            l.nombre AS lector_nombre,
            l.folio AS lector_folio,
            b.titulo AS libro_titulo,
            b.isbn AS libro_isbn,
            p.fecha_prestamo,
            p.fecha_vencimiento,
            COALESCE(p.fecha_devolucion, 'Pendiente') AS fecha_devolucion,
            p.estado
        FROM prestamos p
        JOIN lectores l ON p.lector_id = l.id
        JOIN libros b ON p.libro_id = b.id
    """
    if solo_activos:
        query += " WHERE p.estado = 'activo' ORDER BY p.fecha_vencimiento ASC"
    else:
        query += " ORDER BY p.id DESC"

    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return rows

def reporte_prestamos_atrasados():
    """
    Reporte: Préstamos atrasados (activos con vencimiento < hoy)
    Cumple con JOIN obligatorio: préstamo + lector + libro
    """
    conn = get_connection()
    cursor = conn.cursor()
    hoy = datetime.now().strftime("%Y-%m-%d")
    
    query = """
        SELECT 
            p.id,
            l.nombre AS lector_nombre,
            l.correo AS lector_correo,
            l.telefono AS lector_telefono,
            b.titulo AS libro_titulo,
            p.fecha_prestamo,
            p.fecha_vencimiento,
            ROUND(JULIANDAY(?) - JULIANDAY(p.fecha_vencimiento)) AS dias_atraso
        FROM prestamos p
        JOIN lectores l ON p.lector_id = l.id
        JOIN libros b ON p.libro_id = b.id
        WHERE p.estado = 'activo' AND p.fecha_vencimiento < ?
        ORDER BY p.fecha_vencimiento ASC
    """
    cursor.execute(query, (hoy, hoy))
    rows = cursor.fetchall()
    conn.close()
    return rows
