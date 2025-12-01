# Sistema de Gestion de Inventario con SQLite Entrega Final
# Permite gestionar productos mediante una base de datos

import sqlite3
from colorama import init, Fore, Style

# Inicializa colorama.
init(autoreset=True)

# Crea la base de datos y tabla de productos (si no existe).
def inicializar_db():
    conn = sqlite3.connect("inventario.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        cantidad INTEGER NOT NULL,           
        precio REAL NOT NULL,
        categoria TEXT)
    ''')
    conn.commit()
    conn.close()
    print(f"{Fore.GREEN}Base de Datos inicializada con exito.\n")

# Valida que el usuario ingrese texto (no permite que esté vacío)
def leer_texto(prompt):
    while True:
        valor = input(prompt).strip()
        if valor == "":
            print(f"{Fore.RED}El nombre no puede estar vacío, intentá nuevamente.")
        else:
            return valor

# Valida que el usuario ingrese un número entero positivo
def leer_numero(prompt):
    while True:
        valor = input(prompt).strip()
        if not valor.isdigit():
            print(f"{Fore.RED}Ingrese un número válido.")
            continue
        numero = int(valor)
        if numero < 0:
            print(f"{Fore.RED}El número no puede ser negativo.")
            continue
        return numero

# Valida que el usuario ingrese un precio válido (puede ser decimal)
def leer_precio(prompt):
    while True:
        valor = input(prompt).strip()
        try:
            precio = float(valor)
            if precio < 0:
                print(f"{Fore.RED}El precio no puede ser negativo.")
                continue
            return precio
        except ValueError:
            print(f"{Fore.RED}Ingrese un precio válido (puede usar decimales con punto, ej: 45.70).")

# Permite registrar un nuevo producto en la base de datos
def agregar_producto():
    print("\n-- Agregar producto --")
    nombre = leer_texto("Nombre: ")
    descripcion = leer_texto("Descripción: ")
    cantidad = leer_numero("Cantidad: ")
    precio = leer_precio("Precio: $")
    categoria = leer_texto("Categoría: ")
    
    conn = sqlite3.connect("inventario.db")
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
        VALUES (?, ?, ?, ?, ?)
    ''', (nombre, descripcion, cantidad, precio, categoria))
    conn.commit()
    conn.close()
    print(f"{Fore.GREEN}Producto '{nombre}' agregado exitosamente.\n")

# Permite visualizar todos los productos registrados
def mostrar_productos():
    print(f"\n{Fore.CYAN}-- Lista de productos --")
    conn = sqlite3.connect("inventario.db")
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM productos')
    productos = cursor.fetchall()
    conn.close()
    
    if not productos:
        print(f"{Fore.YELLOW}No hay productos registrados.\n")
        return
    
    for p in productos:
        id_prod, nombre, descripcion, cantidad, precio, categoria = p
        print(f"{Fore.WHITE}ID: {Fore.YELLOW}{id_prod}{Fore.WHITE} | Nombre: {Fore.CYAN}{nombre}{Fore.WHITE} | Descripción: {descripcion}")
        print(f"   Cantidad: {Fore.MAGENTA}{cantidad}{Fore.WHITE} | Precio: {Fore.GREEN}${precio:.2f}{Fore.WHITE} | Categoría: {categoria}")
        print("-" * 60)
    print()

# Permite buscar productos por ID, nombre o categoria
def buscar_producto():
    print(f"\n{Fore.CYAN}-- Buscar producto --")
    print("1. Buscar por ID")
    print("2. Buscar por nombre")
    print("3. Buscar por categoría")
    opcion = input("Seleccione tipo de búsqueda (1-3): ").strip()
    
    conn = sqlite3.connect("inventario.db")
    cursor = conn.cursor()
    encontrados = []
    
    if opcion == '1':
        id_buscar = leer_numero("Ingrese el ID del producto: ")
        cursor.execute('SELECT * FROM productos WHERE id = ?', (id_buscar,))
        resultado = cursor.fetchone()
        if resultado:
            encontrados = [resultado]
    elif opcion == '2':
        termino = leer_texto("Ingrese el nombre: ").lower()
        cursor.execute('SELECT * FROM productos WHERE LOWER(nombre) LIKE ?', (f'%{termino}%',))
        encontrados = cursor.fetchall()
    elif opcion == '3':
        termino = leer_texto("Ingrese la categoría: ").lower()
        cursor.execute('SELECT * FROM productos WHERE LOWER(categoria) LIKE ?', (f'%{termino}%',))
        encontrados = cursor.fetchall()
    else:
        print("Opción no válida.\n")
        conn.close()
        return
    
    conn.close()
    
    if not encontrados:
        print(f"{Fore.YELLOW}No se encontraron coincidencias.\n")
    else:
        print(f"{Fore.GREEN}Se encontraron {len(encontrados)} resultado(s):")
        for p in encontrados:
            id_prod, nombre, descripcion, cantidad, precio, categoria = p
            print(f"{Fore.WHITE}ID: {Fore.YELLOW}{id_prod}{Fore.WHITE} | Nombre: {Fore.CYAN}{nombre}{Fore.WHITE} | Descripción: {descripcion}")
            print(f"   Cantidad: {Fore.MAGENTA}{cantidad}{Fore.WHITE} | Precio: {Fore.GREEN}${precio:.2f}{Fore.WHITE} | Categoría: {categoria}")
            print("-" * 60)
        print()

# Permite eliminar un producto por ID
def eliminar_producto():
    print(f"\n{Fore.CYAN}-- Eliminar producto --")
    mostrar_productos()
    
    conn = sqlite3.connect("inventario.db")
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM productos')
    if cursor.fetchone()[0] == 0:
        print(f"{Fore.YELLOW}No hay productos para eliminar.\n")
        conn.close()
        return
    
    while True:
        entrada = input("Ingrese el ID del producto a eliminar (o 'c' para cancelar): ").strip()
        if entrada.lower() == 'c':
            print(f"{Fore.YELLOW}Operación cancelada.\n")
            conn.close()
            return
        if not entrada.isdigit():
            print(f"{Fore.RED}Ingrese un ID válido.")
            continue
        
        id_producto = int(entrada)
        cursor.execute('SELECT nombre FROM productos WHERE id = ?', (id_producto,))
        resultado = cursor.fetchone()
        
        if resultado is None:
            print(f"{Fore.RED}No existe un producto con ese ID. Intente nuevamente.")
            continue
        
        cursor.execute('DELETE FROM productos WHERE id = ?', (id_producto,))
        conn.commit()
        conn.close()
        print(f"{Fore.GREEN}Producto '{resultado[0]}' eliminado exitosamente.\n")
        return

# Permite actualizar datos de un producto mediante su ID
def actualizar_producto():
    print(f"\n{Fore.CYAN}-- Actualizar producto --")
    mostrar_productos()
    
    conn = sqlite3.connect("inventario.db")
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM productos')
    if cursor.fetchone()[0] == 0:
        print("No hay productos para actualizar.\n")
        conn.close()
        return
    
    while True:
        entrada = input("Ingrese el ID del producto a actualizar (o 'c' para cancelar): ").strip()
        if entrada.lower() == 'c':
            print("Operación cancelada.\n")
            conn.close()
            return
        if not entrada.isdigit():
            print("Ingrese un ID válido.")
            continue
        
        id_producto = int(entrada)
        cursor.execute('SELECT * FROM productos WHERE id = ?', (id_producto,))
        resultado = cursor.fetchone()
        
        if resultado is None:
            print("No existe un producto con ese ID. Intente nuevamente.")
            continue
        
        id_prod, nombre_actual, desc_actual, cant_actual, precio_actual, cat_actual = resultado
        print(f"\nProducto actual: {nombre_actual}")
        print(f"Descripción: {desc_actual}")
        print(f"Cantidad: {cant_actual}")
        print(f"Precio: ${precio_actual:.2f}")
        print(f"Categoría: {cat_actual}\n")
        
        print("Ingrese los nuevos datos (presione Enter para mantener el valor actual):")
        
        nombre_input = input(f"Nombre [{nombre_actual}]: ").strip()
        nombre = nombre_input if nombre_input else nombre_actual
        
        desc_input = input(f"Descripción [{desc_actual}]: ").strip()
        descripcion = desc_input if desc_input else desc_actual
        
        cant_input = input(f"Cantidad [{cant_actual}]: ").strip()
        cantidad = int(cant_input) if cant_input.isdigit() else cant_actual
        
        precio_input = input(f"Precio [{precio_actual:.2f}]: ").strip()
        try:
            precio = float(precio_input) if precio_input else precio_actual
        except ValueError:
            precio = precio_actual
        
        cat_input = input(f"Categoría [{cat_actual}]: ").strip()
        categoria = cat_input if cat_input else cat_actual
        
        cursor.execute('''
            UPDATE productos 
            SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
            WHERE id = ?
        ''', (nombre, descripcion, cantidad, precio, categoria, id_producto))
        conn.commit()
        conn.close()
        print(f"{Fore.GREEN}Producto '{nombre}' actualizado exitosamente.\n")
        return

# Permite generar un reporte de productos con  bajo stock
def reporte_bajo_stock():
    print(f"\n{Fore.CYAN}-- Reporte de Bajo Stock --")
    limite = leer_numero("Ingrese el límite de cantidad: ")
    
    conn = sqlite3.connect("inventario.db")
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM productos WHERE cantidad <= ?', (limite,))
    productos = cursor.fetchall()
    conn.close()
    
    if not productos:
        print(f"{Fore.YELLOW}No hay productos con cantidad igual o inferior a {limite}.\n")
        return
    
    print(f"{Fore.RED}Advertencia: Productos con cantidad <= {limite}:")
    for p in productos:
        id_prod, nombre, descripcion, cantidad, precio, categoria = p
        print(f"{Fore.WHITE}ID: {Fore.YELLOW}{id_prod}{Fore.WHITE} | Nombre: {Fore.CYAN}{nombre}{Fore.WHITE} | Cantidad: {Fore.RED}{cantidad}")
        print(f"   Descripción: {descripcion} | Precio: {Fore.GREEN}${precio:.2f}{Fore.WHITE} | Categoría: {categoria}")
        print("-" * 60)
    print()

# Permite mostrar el menu principal con todas las opciones disponibles
def mostrar_menu():
    print(f"\n{Fore.CYAN}{'='*50}")
    print(f"{Fore.YELLOW}{Style.BRIGHT}Sistema de Gestión Básica De Productos")
    print(f"{Fore.CYAN}{'='*50}")
    print(f"{Fore.GREEN}1. Agregar producto")
    print(f"{Fore.BLUE}2. Mostrar productos")
    print(f"{Fore.MAGENTA}3. Buscar producto")
    print(f"{Fore.CYAN}4. Actualizar producto")
    print(f"{Fore.RED}5. Eliminar producto")
    print(f"{Fore.YELLOW}6. Reporte de bajo stock")
    print(f"{Fore.WHITE}7. Salir")
    print(f"{Fore.CYAN}{'='*50}")

# Muestra el menu y gestiona las opciones seleccionadas por el usuario
def main():
    inicializar_db()
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción (1-7): ").strip()
        
        if opcion == '1':
            agregar_producto()
        elif opcion == '2':
            mostrar_productos()
        elif opcion == '3':
            buscar_producto()
        elif opcion == '4':
            actualizar_producto()
        elif opcion == '5':
            eliminar_producto()
        elif opcion == '6':
            reporte_bajo_stock()
        elif opcion == '7':
            print(f"{Fore.GREEN}Saliendo del programa. ¡Hasta luego!")
            break
        else:
            print(f"{Fore.RED}Opción no válida. Intente de nuevo.\n")




if __name__ == "__main__":
    main()