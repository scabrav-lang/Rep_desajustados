from datetime import datetime
import csv
import json
import os

CARPETA_RESULTADOS = "resultados"  

def cargar_dataset(ruta_archivo):
    """Lee el dataset con csv.reader y devuelve (encabezado, filas)."""
    try:
        archivo = open(ruta_archivo, "r", encoding="utf-8", newline="")
    except FileNotFoundError:
        print("No se encontró el archivo:", ruta_archivo)
        return [], []

    lector = csv.reader(archivo)
    todas = list(lector)     
    archivo.close()

    if len(todas) == 0:
        print("El archivo está vacío.")
        return [], []

    encabezado = todas[0]
    filas = todas[1:]
    return encabezado, filas

def limpiar_nombre(texto):
    """Deja solo letras, números, guion y guion bajo (los espacios pasan a _)."""
    texto = texto.strip().replace(" ", "_")
    limpio = ""
    for caracter in texto:
        if caracter.isalnum() or caracter == "_" or caracter == "-":
            limpio = limpio + caracter
    return limpio


def preparar_carpeta():
    """Crea la carpeta de resultados si no existe."""
    if not os.path.exists(CARPETA_RESULTADOS):
        os.makedirs(CARPETA_RESULTADOS)


def guardar_csv(nombre, encabezado, filas):
    """Guarda una tabla (encabezado + filas) en resultados/<nombre>.csv.
    Devuelve la ruta del archivo creado."""
    preparar_carpeta()
    ruta = os.path.join(CARPETA_RESULTADOS, nombre + ".csv")
    archivo = open(ruta, "w", encoding="utf-8", newline="")
    escritor = csv.writer(archivo)
    escritor.writerow(encabezado)
    escritor.writerows(filas)
    archivo.close()
    return ruta


def guardar_json(nombre, datos):
    """Guarda un diccionario (o lista) en resultados/<nombre>.json.
    Devuelve la ruta del archivo creado."""
    preparar_carpeta()
    ruta = os.path.join(CARPETA_RESULTADOS, nombre + ".json")
    archivo = open(ruta, "w", encoding="utf-8")
    json.dump(datos, archivo, indent=4, ensure_ascii=False)
    archivo.close()
    return ruta

def listar_guardados():
    """Devuelve la lista de archivos .csv y .json guardados (vacía si no hay)."""
    if not os.path.exists(CARPETA_RESULTADOS):
        return []
    guardados = []
    for nombre in os.listdir(CARPETA_RESULTADOS):
        if nombre.endswith(".csv") or nombre.endswith(".json"):
            guardados.append(nombre)
    guardados.sort()
    return guardados


def cargar_csv_guardado(nombre_archivo):
    """Lee un CSV guardado y devuelve (encabezado, filas)."""
    ruta = os.path.join(CARPETA_RESULTADOS, nombre_archivo)
    archivo = open(ruta, "r", encoding="utf-8", newline="")
    todas = list(csv.reader(archivo))
    archivo.close()
    if len(todas) == 0:
        return [], []
    return todas[0], todas[1:]


def cargar_json_guardado(nombre_archivo):
    """Lee un JSON guardado y devuelve su contenido (diccionario o lista)."""
    ruta = os.path.join(CARPETA_RESULTADOS, nombre_archivo)
    archivo = open(ruta, "r", encoding="utf-8")
    datos = json.load(archivo)
    archivo.close()
    return datos


def ruta_resultado(nombre_archivo):
    """Ejemplo: ruta_resultado("resumen.json") -> "resultados/resumen.json"."""
    return os.path.join(CARPETA_RESULTADOS, nombre_archivo)

def formatear_json(datos):
    """Devuelve el contenido en texto con sangría, listo para imprimir."""
    return json.dumps(datos, indent=4, ensure_ascii=False)

def registrar_historial(termino_buscado, cantidad_resultados):
    """Guarda silenciosamente una línea en historial.csv con la fecha, hora, término y resultados."""
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    archivo = open("historial.csv", "a", encoding="utf-8", newline="")
    escritor = csv.writer(archivo)
    
    escritor.writerow([fecha_hora, termino_buscado, f"{cantidad_resultados} resultados"])
    archivo.close()

def mostrar_historial():
    """Lee e imprime en pantalla el contenido del archivo historial.csv."""
    try:
        archivo = open("historial.csv", "r", encoding="utf-8")
        lector = csv.reader(archivo)
        todas = list(lector)
        archivo.close()

        if len(todas) == 0:
            print("\nEl historial está vacío.\n")
            return

        print("\n=== HISTORIAL DE CONSULTAS ===")
        for fila in todas:
            if fila:  # Evita imprimir líneas vacías si las hay
                print(f"[{fila[0]}] Término: '{fila[1]}' -> {fila[2]}")
        print("===============================\n")

    except FileNotFoundError:
        print("\nAún no hay historial registrado (el archivo historial.csv no existe).\n")

RUTA_HISTORIAL = "historial.csv"
RUTA_RESUMEN = "resumen.json"


def leer_historial():
    """Devuelve el historial como texto (para mostrarlo en la interfaz)."""
    try:
        with open(RUTA_HISTORIAL, "r", encoding="utf-8", newline="") as archivo:
            filas = list(csv.reader(archivo))
    except FileNotFoundError:
        return "Aún no hay historial registrado."

    lineas = []
    for fila in filas:
        if len(fila) >= 3:
            lineas.append(f"[{fila[0]}] Consulta: '{fila[1]}' -> {fila[2]}")

    if len(lineas) == 0:
        return "El historial está vacío."
    total = len(lineas)
    return "=== HISTORIAL DE CONSULTAS ===\n" + "\n".join(lineas) + f"\n\nTotal de consultas: {total}"


def leer_resumen():
    """Devuelve el contenido de resumen.json como texto (para la interfaz)."""
    try:
        with open(RUTA_RESUMEN, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        return "Aún no existe resumen.json."
    except json.JSONDecodeError:
        return "resumen.json no es un JSON válido."
    return "=== RESUMEN AUTOMÁTICO ===\n" + formatear_json(datos)


def exportar_csv_en_ruta(ruta, encabezado, filas):
    """Exporta una tabla a la ruta elegida por el usuario.
    Devuelve la ruta guardada, o None si no había datos o falló."""
    if len(filas) == 0:
        return None
    if not ruta.lower().endswith(".csv"):
        ruta = ruta + ".csv"
    try:
        with open(ruta, "w", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(encabezado)
            escritor.writerows(filas)
    except OSError as error:
        print(f"No se pudo guardar '{ruta}': {error}")
        return None
    return ruta


def tabla_de_consulta(ruta_dataset, tipo, parametro):
    """Devuelve (encabezado, filas) de una consulta, lista para exportar.
    tipo: "buscar", "estadisticas" o "agrupar"."""
    encabezado, filas = cargar_dataset(ruta_dataset)
    if not encabezado:
        return [], []

    if tipo == "buscar":
        termino = parametro.lower().strip()
        encontradas = []
        for fila in filas:
            for valor in fila:
                if valor.lower().strip() == termino:
                    encontradas.append(fila)
                    break
        return encabezado, encontradas

    indice = -1
    for i in range(len(encabezado)):
        if encabezado[i] == parametro:
            indice = i
    if indice == -1:
        return [], []

    if tipo == "estadisticas":
        numeros = []
        for fila in filas:
            if indice < len(fila):
                try:
                    numeros.append(float(fila[indice]))
                except ValueError:
                    continue
        if len(numeros) == 0:
            return [], []
        promedio = sum(numeros) / len(numeros)
        return ["estadistica", "valor"], [
            ["registros", len(numeros)],
            ["maximo", max(numeros)],
            ["minimo", min(numeros)],
            ["promedio", round(promedio, 2)],
        ]

    if tipo == "agrupar":
        conteo = {}
        for fila in filas:
            valor = fila[indice].strip() if indice < len(fila) else ""
            if valor == "":
                valor = "(vacío)"
            conteo[valor] = conteo.get(valor, 0) + 1

        lista = []
        for categoria in conteo:
            lista.append((conteo[categoria], categoria))
        lista.sort(reverse=True)

        resultado = []
        for cantidad, categoria in lista:
            resultado.append([categoria, cantidad, f"{cantidad * 100 / len(filas):.1f}%"])
        return [parametro, "cantidad", "porcentaje"], resultado

    return [], []
