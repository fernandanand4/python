# Generadores: producen turnos infinitos con yield
def generar_perfumeria():
    numero = 1
    while True:
        yield f"P-{numero}"
        numero += 1

def generar_farmacia():
    numero = 1
    while True:
        yield f"F-{numero}"
        numero += 1

def generar_cosmetica():
    numero = 1
    while True:
        yield f"C-{numero}"
        numero += 1

# Un generador por área, cada uno con su propio contador
turno_perfumeria = generar_perfumeria()
turno_farmacia = generar_farmacia()
turno_cosmetica = generar_cosmetica()

# Decorador: imprime encabezado y pie alrededor del turno
def decorar_ticket(funcion):
    def envoltura(*args, **kwargs):
        print("\n-----------------------------")
        print("Su turno es:")
        resultado = funcion(*args, **kwargs)
        print("Aguarde y será atendido")
        print("-----------------------------\n")
        return resultado
    return envoltura

@decorar_ticket
def imprimir_ticket(generador):
    turno = next(generador)
    print(f"   >>> {turno} <<<")
    return turno