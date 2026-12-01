import random


def elegir_palabra(*palabras):
    """Devuelve una palabra aleatoria en minúsculas."""
    if not palabras:
        return ""

    return random.choice(palabras).strip().lower()


def mostrar_tablero(palabra_secreta, letras_acertadas):
    """Devuelve la palabra con las letras desconocidas ocultas."""
    tablero = []

    for letra in palabra_secreta:
        if letra in letras_acertadas:
            tablero.append(letra)
        else:
            tablero.append("_")

    return " ".join(tablero)


def pedir_letra(letras_usadas):
    """Solicita una letra válida y no utilizada."""
    while True:
        letra = input("Ingresa una letra: ").strip().lower()

        if len(letra) != 1 or not letra.isalpha():
            print("Debes ingresar una sola letra.")
        elif letra in letras_usadas:
            print("Ya utilizaste esa letra.")
        else:
            return letra


def verificar_ganador(palabra_secreta, letras_acertadas):
    """Comprueba si se descubrieron todas las letras."""
    return all(letra in letras_acertadas for letra in palabra_secreta)


def iniciar_ahorcado(*palabras, **configuracion):
    """Inicia una partida de ahorcado."""
    if not palabras:
        print("No se proporcionaron palabras.")
        return

    vidas = configuracion.get("vidas", 6)
    pista = configuracion.get("pista", "Sin pista disponible")

    palabra_secreta = elegir_palabra(*palabras)
    letras_acertadas = set()
    letras_usadas = set()

    print("\n--- Juego del Ahorcado ---")
    print(f"Pista: {pista}")
    print(f"Vidas: {vidas}")

    while vidas > 0:
        print(f"\nPalabra: {mostrar_tablero(palabra_secreta, letras_acertadas)}")
        print(f"Letras usadas: {', '.join(sorted(letras_usadas)) or 'ninguna'}")
        print(f"Vidas restantes: {vidas}")

        letra = pedir_letra(letras_usadas)
        letras_usadas.add(letra)

        if letra in palabra_secreta:
            letras_acertadas.add(letra)
            print("¡Letra correcta!")
        else:
            vidas -= 1
            print("Letra incorrecta.")

        if verificar_ganador(palabra_secreta, letras_acertadas):
            print(f"\n¡Ganaste! La palabra era: {palabra_secreta}")
            return

    print(f"\nPerdiste. La palabra era: {palabra_secreta}")


if __name__ == "__main__":
    iniciar_ahorcado(
        "python",
        "variable",
        "funcion",
        vidas=6,
        pista="Conceptos relacionados con Python",
    )
   