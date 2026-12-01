
# 1. Mostramos un encabezado claro para presentar la herramienta
print("=========================================\n   CALCULADORA DE COMISIONES (13%)\n=========================================\n")

# 2. Solicitamos el nombre del vendedor
nombre_vendedor = input("Por favor, ingresa tu nombre: ")

# 3. Solicitamos el monto de ventas
ventas_texto = input("Ingresa el total de tus ventas este mes ($): ")

# 4. Convertimos el texto a número decimal (float)
ventas_numero = float(ventas_texto)

# 5. Definimos el porcentaje de comisión
porcentaje_comision = 13

# 6. Calculamos la comisión
comision_exacta = ventas_numero * porcentaje_comision / 100

# 7. Redondeamos a dos decimales
comision_final = round(comision_exacta, 2)

# 8. Imprimimos el reporte final
print(f"\nHola {nombre_vendedor}, tus comisiones de este mes son de: ${comision_final}")


