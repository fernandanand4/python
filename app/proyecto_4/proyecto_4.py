
# ==========================================
# PROYECTO 4: GESTOR DE INVENTARIO GAMER 1.0
# ==========================================

# 1. Mostramos el encabezado del sistema de inventario
print("=========================================")
print("       GESTOR DE INVENTARIO GAMER 1.0")
print("=========================================\n")


# 2. TUPLA: Definimos las categorías oficiales
# Las tuplas no se pueden modificar después de crearlas
categorias_oficiales = ("Consolas", "Videojuegos", "Accesorios")

print(f"Categorías oficiales del sistema: {categorias_oficiales}\n")


# 3. LISTA: Creamos una lista con los productos iniciales
productos = [
    "PlayStation 5",
    "Zelda Tears of the Kingdom",
    "Control DualSense"
]


# 4. DICCIONARIOS: Relacionamos productos con precios y stock
precios = {
    "PlayStation 5": 500.00,
    "Zelda Tears of the Kingdom": 70.00,
    "Control DualSense": 75.00
}

stock = {
    "PlayStation 5": 4,
    "Zelda Tears of the Kingdom": 12,
    "Control DualSense": 0  # Este producto está agotado
}


# 5. Mostramos la lista inicial de productos
print(f"Catálogo actual ({len(productos)} productos): {productos}\n")


# 6. Solicitamos los datos de un nuevo producto
print("--- AGREGAR NUEVO PRODUCTO ---")

nuevo_producto = input("Nombre del nuevo producto: ")
nuevo_precio = float(input("Precio del producto ($): "))
nuevo_stock = int(input("Cantidad inicial en bodega: "))


# 7. Agregamos el producto a la lista y a los diccionarios
productos.append(nuevo_producto)

precios[nuevo_producto] = nuevo_precio
stock[nuevo_producto] = nuevo_stock


# 8. Consultamos un producto
print("\n--- CONSULTA DE DISPONIBILIDAD ---")
print(f"Lista actualizada: {productos}")

consulta = input("Escribe el nombre exacto del producto que deseas revisar: ")


# 9. BOOLEANOS: Comprobamos si el producto existe
existe_en_catalogo = consulta in precios


# 10. Utilizamos .get() para consultar los valores
# Si el producto no existe, devuelve los valores predeterminados
precio_producto = precios.get(consulta, 0.0)
cantidad_producto = stock.get(consulta, 0)


# 11. Comprobamos si hay unidades disponibles
hay_stock = cantidad_producto > 0


# 12. Imprimimos el reporte final
print("\n=========================================")
print("           REPORTE DEL PRODUCTO")
print("=========================================")

print(f"Producto consultado: {consulta}")
print(f"¿Existe en el catálogo?: {existe_en_catalogo}")
print(f"Precio unitario: ${precio_producto}")
print(f"Unidades en bodega: {cantidad_producto}")
print(f"¿Disponible para venta inmediata?: {hay_stock}")
print(f"Categoría asignada (desde tupla): {categorias_oficiales[1]}")


# 13. Mostramos el inventario completo
print("\n=========================================")
print("          RESUMEN DEL INVENTARIO")
print("=========================================")

for producto in productos:
    print(
        f"Producto: {producto} | "
        f"Precio: ${precios[producto]} | "
        f"Stock: {stock[producto]}"
    )

print("\n=========================================")
print("             FIN DEL PROGRAMA")
print("=========================================")

