# 📚 Sistema de Gestión de Biblioteca (Tkinter + SQLite)

Aplicación de escritorio en Python para la administración de acervo, lectores y préstamos de una biblioteca escolar o universitaria. Desarrollado como proyecto final para la materia de **Tópicos Avanzados de Programación (Unidad 1)**.

---

## 🚀 Características y Reglas del Negocio

El sistema cumple rigurosamente con los requisitos especificados:

- **Entidad A - Libros:** Gestión de ISBN, título, autor, categoría, año, stock total y stock disponible.
- **Entidad B - Lectores:** Gestión de folio, nombre, correo, teléfono, tipo (`alumno`, `docente`, `externo`) y estado (`activo`/`inactivo`).
- **Movimiento - Préstamo:**
  - Asignación de Lector + Libro.
  - Vence automáticamente en **7 días**.
  - **Descuenta 1** del stock disponible.
- **Cierre - Devolución:**
  - Registro de fecha de devolución.
  - **Suma 1** al stock disponible (sin exceder el total).
- **Reporte - Préstamos Atrasados:**
  - Detección en tiempo real de préstamos activos con fecha de vencimiento menor a hoy (`< hoy`), calculando los días de retraso.
- **Reglas de Integridad:**
  - ❌ No presta libros sin stock ni a lectores inactivos.
  - ❌ Un lector no puede tener dos préstamos activos del mismo libro.
  - 🛡️ **Protección de borrado:** No permite eliminar libros o lectores con préstamos activos; en su lugar, ofrece la opción de desactivarlos.
  - 🔗 **JOIN obligatorio:** Consultas de préstamos y reportes realizadas vinculando el préstamo con el nombre del lector y el título del libro (`JOIN lectores`, `JOIN libros`).

---

## 🗄️ Modelo de Base de Datos (SQLite)

Tablas creadas automáticamente:
1. `usuarios_sistema (id, username UNIQUE, password_hash, rol, activo)`
2. `libros (id, isbn UNIQUE, titulo, autor, categoria, anio, stock_total, stock_disponible, activo)`
3. `lectores (id, folio UNIQUE, nombre, correo UNIQUE, telefono, tipo, activo)`
4. `prestamos (id, lector_id FK, libro_id FK, fecha_prestamo, fecha_vencimiento, fecha_devolucion, estado)`

---

## 🔑 Credenciales por Defecto

Al ejecutar la aplicación por primera vez, se crea el usuario administrador:
- **Usuario:** `admin`
- **Contraseña:** `admin123`

---

## 💻 Requisitos y Ejecución

Solo necesitas tener instalado **Python 3.8+** (utiliza librerías estándar `tkinter` y `sqlite3`, por lo que **no requiere instalar paquetes externos con pip**).

Para ejecutar:
```bash
python main.py
```

---

## 📤 Pasos para subir el proyecto a GitHub

1. Abre tu terminal en la carpeta del proyecto:
   ```bash
   cd C:\Users\Donov\.gemini\antigravity\scratch\sistema_biblioteca
   ```

2. Inicializa el repositorio Git:
   ```bash
   git init
   ```

3. Agrega todos los archivos al seguimiento:
   ```bash
   git add .
   ```

4. Realiza tu primer commit:
   ```bash
   git commit -m "Commit inicial: Sistema de Biblioteca con Tkinter y SQLite"
   ```

5. Renombra la rama a `main`:
   ```bash
   git branch -M main
   ```

6. Crea un repositorio vacío en [GitHub](https://github.com/new) (por ejemplo `sistema-biblioteca-python`) y vincula el remoto:
   ```bash
   git remote add origin https://github.com/TU_USUARIO/TU_REPOSITORIO.git
   ```

7. Sube tu código:
   ```bash
   git push -u origin main
   ```
