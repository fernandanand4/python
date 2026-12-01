# ==============================================================================
# BLOQUE 1: IMPORTACIONES (Cliente HTTP y Configuración)
# ==============================================================================


# 'requests': Es la librería estándar de facto en Python para realizar peticiones HTTP
# (GET, POST, PUT, DELETE). Nota: Es una librería externa, por lo que requiere
# haber ejecutado 'pip install requests' en el entorno.
import requests


# Importamos la URL base del endpoint y el límite de tiempo de espera desde 'config.py'.
from config import URL_BASE_POKEAPI, TIMEOUT_SEGUNDOS




# ==============================================================================
# BLOQUE 2: TRANSFORMACIÓN Y LIMPIEZA DE DATOS (Data Mapping / DTO)
# ==============================================================================


# Recibe 'data_cruda', que es el diccionario gigante (con cientos de líneas) que
# responde PokéAPI, y devuelve un diccionario pequeño y limpio con solo lo que usamos.
def formatear_datos_pokemon(data_cruda):
    return {
        # Extraemos el número de Pokédex nacional (entero) y el nombre oficial (string)
        "id": data_cruda["id"],
        "nombre": data_cruda["name"],


        # LIST COMPREHENSION SOBRE JSON ANIDADO:
        # En PokéAPI, 'types' es una lista de diccionarios con esta estructura:
        # [{"slot": 1, "type": {"name": "electric", "url": "..."}}]
        # Recorremos cada elemento 't', entramos a la clave "type" y luego a "name",
        # obteniendo una lista limpia de strings. Ejemplo: ["grass", "poison"].
        "tipos": [t["type"]["name"] for t in data_cruda["types"]],


        # CONVERSIÓN DE UNIDADES DE LA API:
        # PokéAPI entrega la altura en decímetros (ej. Pikachu = 4 dm -> 0.4 m)
        # y el peso en hectogramos (ej. Pikachu = 60 hg -> 6.0 kg).
        # Dividimos entre 10 ('/') para obtener metros y kilogramos en punto flotante (float).
        "altura_m": data_cruda["height"] / 10,
        "peso_kg": data_cruda["weight"] / 10,


        # DICT COMPREHENSION (Comprensión de Diccionarios):
        # Transforma una lista de estadísticas complejas en un diccionario clave-valor directo.
        # De: [{"base_stat": 35, "stat": {"name": "hp"}}, ...]
        # A:  {"hp": 35, "attack": 55, "defense": 40, ...}
        "estadisticas": {
            stat["stat"]["name"]: stat["base_stat"] for stat in data_cruda["stats"]
        }
    }




# ==============================================================================
# BLOQUE 3: CONSULTA INDIVIDUAL Y PATRÓN DE RETORNO DUAL (dato, error)
# ==============================================================================


def obtener_pokemon_por_id_o_nombre(identificador):
    # SANITIZACIÓN DE ENTRADA DEL USUARIO:
    # - '.strip()' elimina espacios accidentales al inicio o final (ej. " pikachu " -> "pikachu").
    # - '.lower()' convierte todo a minúsculas (ej. "PIKACHU" -> "pikachu"), ya que
    #   PokéAPI es sensible a mayúsculas y devuelve error 404 si envías "Pikachu".
    #
    # NOTA TÉCNICA: Se asume que 'identificador' entra como string (ej. desde un input()).
    # Si alguien pasara un número entero puro (25 sin comillas), '.strip()' lanzaría AttributeError.
    url = f"{URL_BASE_POKEAPI}/{identificador.strip().lower()}"
    
    try:
        # Realizamos una petición HTTP GET sincrónica.
        # 'timeout=TIMEOUT_SEGUNDOS' evita que el programa quede congelado infinitamente
        # si el servidor remoto no responde.
        respuesta = requests.get(url, timeout=TIMEOUT_SEGUNDOS)
        
        # Evaluamos el código de estado HTTP (Status Code) devuelto por el servidor:
        if respuesta.status_code == 200:
            # 200 OK: El servidor encontró el Pokémon.
            # 'respuesta.json()' parsea el cuerpo de la respuesta HTTP a un diccionario Python,
            # lo pasamos por nuestra función limpiadora y devolvemos una tupla: (datos, None).
            return formatear_datos_pokemon(respuesta.json()), None


        elif respuesta.status_code == 404:
            # 404 Not Found: La conexión funcionó, pero el Pokémon buscado no existe.
            return None, f"No existe ningún Pokémon con el nombre o número '{identificador}'."


        else:
            # Cualquier otro código (500 Internal Server Error, 429 Too Many Requests, 503, etc.).
            return None, f"Error del servidor remoto (Código HTTP: {respuesta.status_code})."
            
    # 'requests.exceptions.RequestException' es la clase padre (base) de TODAS las
    # excepciones de red de la librería requests (ConnectionError, Timeout, TooManyRedirects, etc.).
    # Capturarla atrapa cualquier fallo físico de internet o caída de DNS sin romper el programa.
    except requests.exceptions.RequestException as error:
        # PATRÓN DE RETORNO DUAL (Estilo Go / Rust):
        # Esta función SIEMPRE devuelve una tupla de 2 elementos: (resultado, mensaje_error).
        # - Si todo sale bien: (diccionario_pokemon, None)
        # - Si algo falla     : (None, "Texto explicando qué pasó")
        return None, f"Fallo de conexión con la API: {error}"




# ==============================================================================
# BLOQUE 4: CONSULTA PAGINADA (Query Parameters)
# ==============================================================================


def obtener_listado_paginado(limite, pagina):
    # CÁLCULO MATEMÁTICO DE PAGINACIÓN (Offset-based pagination):
    # - 'limite' (limit): Cuántos Pokémon traer por página (ej. 20).
    # - 'offset'        : Cuántos Pokémon saltar desde el inicio.
    # Ejemplo con limite = 20:
    #   - Página 1: (1 - 1) * 20 = 0  -> Trae del 1 al 20.
    #   - Página 2: (2 - 1) * 20 = 20 -> Salta 20 y trae del 21 al 40.
    #   - Página 3: (3 - 1) * 20 = 40 -> Salta 40 y trae del 41 al 60.
    offset = (pagina - 1) * limite


    # Diccionario con los parámetros de consulta (Query Params).
    parametros = {"limit": limite, "offset": offset}
    
    try:
        # Al pasar 'params=parametros', 'requests' construye y codifica la URL automáticamente:
        # "https://pokeapi.co/api/v2/pokemon?limit=20&offset=0"
        # Es mucho más seguro y limpio que concatenar strings manualmente con '?' y '&'.
        respuesta = requests.get(URL_BASE_POKEAPI, params=parametros, timeout=TIMEOUT_SEGUNDOS)
        
        if respuesta.status_code == 200:
            data = respuesta.json()
            # Devolvemos un diccionario estructurado con metadatos útiles para la paginación:
            # - "total"     : Cantidad total de Pokémon en toda la API (para calcular total de páginas).
            # - "offset"    : Desde qué índice empezamos (útil para numerar la lista en pantalla).
            # - "resultados": Lista de diccionarios pequeños [{"name": "bulbasaur", "url": "..."}, ...].
            return {
                "total": data["count"],
                "offset": offset,
                "resultados": data["results"]
            }, None


        return None, f"No se pudo recuperar el catálogo (Código HTTP: {respuesta.status_code})."
        
    except requests.exceptions.RequestException as error:
        return None, f"Fallo de conexión con la API: {error}"

# Carlos Daza, 6 min
proyecto_12.py

# ==============================================================================
# INSTRUCCIONES DE INSTALACIÓN DE DEPENDENCIAS (Entorno Virtual / Terminal)
# ==============================================================================
# 'requests' es la única librería de terceros en este proyecto.
# DUDA COMÚN: "¿Por qué a veces falla 'pip install requests' y funciona
# 'python -m pip install requests'?"
# RESPUESTA: Si tienes varias versiones de Python instaladas en tu computadora,
# 'pip' a secas puede instalar la librería en una versión distinta a la que usa
# tu editor. Ejecutar 'python -m pip' garantiza que el paquete se instale
# exactamente dentro del intérprete Python activo.
# pip install requests
# python -m pip install requests




# ==============================================================================
# BLOQUE 1: IMPORTACIONES MODULARES (Arquitectura en Capas)
# ==============================================================================


# Importamos únicamente los elementos estrictamente necesarios de cada módulo local.
# Esto mantiene el espacio de nombres (namespace) limpio y deja explícito de dónde
# proviene cada función.
from config import RUTA_ARCHIVO_JSON
from almacenamiento import cargar_pokedex_local, guardar_pokemon_en_json
from api_cliente import obtener_pokemon_por_id_o_nombre, obtener_listado_paginado




# ==============================================================================
# BLOQUE 2: CAPA DE PRESENTACIÓN (Formateo Visual en Consola)
# ==============================================================================


def mostrar_ficha_pokemon(pokemon):
    print("\n=================================================")
    
    # FORMATEO NUMÉRICO CON CEROS A LA IZQUIERDA (:03d):
    # - 'd' indica número entero decimal.
    # - '03' rellena con ceros a la izquierda hasta completar 3 dígitos.
    #   Ejemplo: 4 -> "004", 25 -> "025", 448 -> "448".
    # - '.upper()' transforma el nombre a MAYÚSCULAS ("lucario" -> "LUCARIO").
    print(f"   #{pokemon['id']:03d} - {pokemon['nombre'].upper()}")
    print("=================================================")
    
    # UNIÓN DE LISTAS A TEXTO (', '.join):
    # 'pokemon["tipos"]' es una lista, ej. ["fighting", "steel"].
    # ', '.join(...) la une en un solo string separado por coma y espacio: "fighting, steel".
    # '.title()' pone en mayúscula la primera letra de cada palabra: "Fighting, Steel".
    print(f"   Tipos:  {', '.join(pokemon['tipos']).title()}")
    print(f"   Altura: {pokemon['altura_m']} m | Peso: {pokemon['peso_kg']} kg")
    print("   Estadísticas Base:")
    
    # ITERACIÓN SOBRE DICCIONARIOS (.items()):
    # 'pokemon["estadisticas"]' es un dict: {"hp": 70, "attack": 110, ...}.
    # '.items()' nos entrega en cada vuelta tanto la clave ('stat') como su valor ('valor').
    # ':<16' alinea el nombre de la estadística a la izquierda reservando 16 caracteres
    # para que los dos puntos ':' queden perfectamente alineados en columna.
    for stat, valor in pokemon["estadisticas"].items():
        print(f"     - {stat:<16}: {valor}")
    print("=================================================")




# ==============================================================================
# BLOQUE 3: CASO DE USO 1 - CONSULTA REMOTA Y PERSISTENCIA LOCAL
# ==============================================================================


def flujo_buscar_pokemon():
    # '.strip()' limpia espacios accidentales antes y después del texto ingresado.
    identificador = input("\nIngresa el NOMBRE o NÚMERO del Pokémon (ej. lucario o 448): ").strip()
    
    # GUARD CLAUSE (Cláusula de Guarda / Retorno Temprano):
    # En Python, un string vacío "" se evalúa como False en un contexto booleano.
    # Si 'not identificador' es True, cortamos la ejecución inmediatamente con 'return'
    # para evitar hacer una petición inútil a internet y evitar anidar todo el código
    # dentro de un 'else' gigante.
    if not identificador:
        print("⚠️ El campo no puede estar vacío.")
        return


    print("🌐 Consultando PokéAPI...")
    
    # DESEMPAQUETADO DE TUPLA (Tuple Unpacking):
    # Recibimos los dos valores que devuelve 'api_cliente.py': (resultado, error).
    pokemon, error = obtener_pokemon_por_id_o_nombre(identificador)


    # Primero verificamos si hubo algún problema (red, 404, timeout).
    if error:
        print(f"❌ {error}")
    else:
        # Si 'error' es None, tenemos garantía de que 'pokemon' contiene un diccionario válido.
        mostrar_ficha_pokemon(pokemon)
        
        # Conectamos la salida de la capa de API con la entrada de la capa de Almacenamiento.
        # 'guardar_pokemon_en_json' devuelve True si era nuevo, o False si ya estaba en el archivo.
        fue_guardado = guardar_pokemon_en_json(pokemon)
        if fue_guardado:
            print(f"💾 '{pokemon['nombre'].capitalize()}' guardado en '{RUTA_ARCHIVO_JSON}'.")
        else:
            print(f"ℹ️ '{pokemon['nombre'].capitalize()}' ya existía en '{RUTA_ARCHIVO_JSON}'.")




# ==============================================================================
# BLOQUE 4: CASO DE USO 2 - CATÁLOGO PAGINADO CON VALIDACIÓN NUMÉRICA
# ==============================================================================


def flujo_listar_todos():
    # Validamos que ambas entradas puedan convertirse a enteros y sean estrictamente positivas (> 0).
    # Pedir página 0 o límite negativo no tiene sentido lógico en paginación.
    try:
        limite = int(input("\n¿Cuántos Pokémon deseas ver por página? (ej. 15): "))
        pagina = int(input("¿Qué número de página deseas consultar? (ej. 1): "))
        if limite <= 0 or pagina <= 0:
            raise ValueError("Los valores deben ser mayores a cero.")
    except ValueError:
        print("⚠️ Entrada inválida: Ingresa números enteros positivos.")
        return


    print("🌐 Descargando listado...")
    datos_pagina, error = obtener_listado_paginado(limite, pagina)


    if error:
        print(f"❌ {error}")
    else:
        # Calculamos el número real del primer Pokémon de esta página para la numeración visual.
        # Si estamos en página 2 con límite 15, 'offset' es 15, así que el primero es el #16.
        inicio = datos_pagina["offset"] + 1
        print(f"\n📋 Catálogo General (Total en API: {datos_pagina['total']} | Página {pagina}):")
        print("-" * 45)
        
        # ENUMERATE CON INICIO PERSONALIZADO (start=inicio):
        # 'enumerate()' recorre la lista entregando (contador, elemento).
        # Al pasar 'start=inicio', evitamos que la numeración siempre empiece en 0 o 1
        # y hacemos que continúe exactamente desde el número correspondiente a la página.
        # ':04d' formatea el índice a 4 dígitos (ej. #0016) porque hoy existen más de 1,000 Pokémon.
        for indice, item in enumerate(datos_pagina["resultados"], start=inicio):
            print(f"   #{indice:04d} -> {item['name'].capitalize()}")
        print("-" * 45)




# ==============================================================================
# BLOQUE 5: CASO DE USO 3 - CONSULTA Y ORDENAMIENTO DE DATOS LOCALES
# ==============================================================================


def flujo_ver_guardados():
    # Leemos la lista de diccionarios desde el archivo JSON local.
    historial = cargar_pokedex_local()
    
    # Si la lista está vacía '[]', informamos al usuario y salimos con retorno temprano.
    if not historial:
        print(f"\n📭 Aún no hay Pokémon guardados en '{RUTA_ARCHIVO_JSON}'.")
        return


    print(f"\n📂 POKÉMON ALMACENADOS LOCALMENTE ({len(historial)}):")
    print("-" * 52)
    
    # ORDENAMIENTO CON FUNCIÓN ANÓNIMA (sorted + lambda):
    # Como los Pokémon se fueron guardando en el JSON según el orden en que los buscaste
    # (ej. primero #448 Lucario y luego #001 Bulbasaur), 'sorted()' crea una copia ordenada
    # de la lista sin alterar el archivo original.
    # - key=lambda x: x["id"] : Le dice a Python: "Para comparar cada diccionario 'x',
    #   fíjate únicamente en el valor numérico de su clave 'id'".
    for p in sorted(historial, key=lambda x: x["id"]):
        tipos = " / ".join(p["tipos"]).title()
        print(f"   #{p['id']:03d} {p['nombre'].capitalize():<15} | Tipos: {tipos}")
    print("-" * 52)




# ==============================================================================
# BLOQUE 6: BUCLE PRINCIPAL DE INTERFAZ Y ENRUTAMIENTO (Controlador)
# ==============================================================================


def iniciar_aplicacion():
    while True:
        print("\n=================================================")
        print("      POKÉDEX MODULAR - CLIENTE REST API")
        print("=================================================")
        print("[1] Buscar Pokémon por nombre o número (y guardar)")
        print("[2] Mostrar catálogo general (paginado)")
        print("[3] Ver Pokémon guardados en JSON local")
        print("[4] Salir")


        # Capturamos la opción como string (sin convertir a int).
        # VENTAJA TÉCNICA: No necesitamos bloque 'try-except' aquí porque cualquier texto
        # inesperado (como "hola" o Enter vacío) simplemente caerá en el 'case _:' de abajo.
        opcion = input("\nSelecciona una opción (1-4): ").strip()


        match opcion:
            case "1":
                flujo_buscar_pokemon()
            case "2":
                flujo_listar_todos()
            case "3":
                flujo_ver_guardados()
            case "4":
                print("👋 Cerrando aplicación. ¡Tus datos quedaron guardados en JSON!")
                break
            # 'case _:' es el comodín (wildcard) de match-case. Equivale al 'else:' final
            # y captura cualquier valor que no haya coincidido con "1", "2", "3" o "4".
            case _:
                print("⚠️ Opción no válida. Elige un número entre 1 y 4.")




# ==============================================================================
# BLOQUE 7: PUNTO DE ENTRADA DE EJECUCIÓN
# ==============================================================================


if __name__ == "__main__":
    iniciar_aplicacion()
    
