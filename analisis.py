import csv
import json
import pandas as pd
from matplotlib.figure import Figure


def generar_resumen_json(ruta_archivo, ruta_salida="resumen.json"):
    total_registros = 0
    generos = set()
    estados_vivienda = set()
    estados_academicos = set()
    ids_estudiantes = set()
    edad_maxima = -1
    edad_minima = 999

    try:
        with open(ruta_archivo, mode='r', encoding='utf-8') as archivo_csv:
            lector = csv.DictReader(archivo_csv)

            for fila in lector:
                total_registros += 1

                # Extraer valores unicos
                if 'Gender' in fila:
                    generos.add(fila['Gender'].strip())
                if 'Housing_Status' in fila:
                    estados_vivienda.add(fila['Housing_Status'].strip())
                if 'End_of_Semester_Status' in fila:
                    estados_academicos.add(fila['End_of_Semester_Status'].strip())
                if 'Student_ID' in fila:
                    ids_estudiantes.add(fila['Student_ID'].strip())

                # Calcular maximos y minimos de edad
                if 'Age' in fila and fila['Age'].isdigit():
                    edad = int(fila['Age'])
                    if edad > edad_maxima:
                        edad_maxima = edad
                    if edad < edad_minima:
                        edad_minima = edad

        # Diccionario con los resultados
        resumen = {
            "Total_Registros": total_registros,
            "Total_Estudiantes": len(ids_estudiantes),
            "Edades": {
                "Minima": edad_minima if edad_minima != 999 else "N/A",
                "Maxima": edad_maxima if edad_maxima != -1 else "N/A"
            },
            "Categorias_Unicas": {
                "Generos": list(generos),
                "Tipos_Vivienda": list(estados_vivienda),
                "Estados_Academicos": list(estados_academicos)
            }
        }

        # Guardar el archivo JSON
        with open(ruta_salida, mode='w', encoding='utf-8') as archivo_json:
            json.dump(resumen, archivo_json, indent=4, ensure_ascii=False)

        print(f"\n[Éxito] Archivo '{ruta_salida}' generado correctamente.")

    except FileNotFoundError:
        print(f"\nError: No se encontró el archivo '{ruta_archivo}'.")


def cargar_datos_pandas(ruta_archivo):
    """Carga el dataset completo usando Pandas."""
    return pd.read_csv(ruta_archivo)


# ==========================================
# CONSULTAS (Entrega 1)
# ==========================================

def buscar_en_dataset(ruta_archivo, termino):
    """Busca un término exacto (sin importar mayúsculas) en cualquier columna."""
    termino = termino.strip()
    if not termino:
        return "Por favor, escribe un término para buscar."
    try:
        df = cargar_datos_pandas(ruta_archivo)
        mascara = df.astype(str).apply(
            lambda col: col.str.lower().str.strip() == termino.lower()
        ).any(axis=1)
        resultados = df[mascara]

        if resultados.empty:
            return f"No se encontraron coincidencias para '{termino}'."

        salida = f"Total de coincidencias para '{termino}': {len(resultados)}\n"
        salida += "-" * 60 + "\n"
        salida += resultados.to_string(index=False)
        return salida
    except Exception as e:
        return f"Error al buscar: {e}"


def estadisticas_columna(ruta_archivo, nombre_columna):
    """Calcula máximo, mínimo y promedio de una columna numérica."""
    if not nombre_columna:
        return "Selecciona una columna primero."
    try:
        df = cargar_datos_pandas(ruta_archivo)
        if nombre_columna not in df.columns:
            return f"La columna '{nombre_columna}' no existe."

        serie = pd.to_numeric(df[nombre_columna], errors='coerce').dropna()
        if serie.empty:
            return f"La columna '{nombre_columna}' no contiene valores numéricos."

        return (
            f"=== Estadísticas de '{nombre_columna}' ===\n"
            f"• Registros válidos: {len(serie)}\n"
            f"• Máximo: {serie.max():.2f}\n"
            f"• Mínimo: {serie.min():.2f}\n"
            f"• Promedio: {serie.mean():.2f}"
        )
    except Exception as e:
        return f"Error al calcular estadísticas: {e}"


def agrupar_por_columna(ruta_archivo, nombre_columna):
    """Agrupa y cuenta registros por categoría en la columna seleccionada."""
    if not nombre_columna:
        return "Selecciona una columna primero."
    try:
        df = cargar_datos_pandas(ruta_archivo)
        if nombre_columna not in df.columns:
            return f"La columna '{nombre_columna}' no existe."

        conteo = df[nombre_columna].fillna("(vacío)").value_counts()
        total = len(df)

        lineas = [f"=== Agrupación por '{nombre_columna}' (Total: {total}) ==="]
        for categoria, cantidad in conteo.items():
            porcentaje = (cantidad * 100) / total
            lineas.append(f"• {categoria}: {cantidad} ({porcentaje:.1f}%)")
        lineas.append(f"\nCategorías distintas: {len(conteo)}")
        return "\n".join(lineas)
    except Exception as e:
        return f"Error al agrupar: {e}"


def nombres_columnas(ruta_archivo):
    """Devuelve la lista de nombres de columna del dataset (usando Pandas)."""
    try:
        return list(cargar_datos_pandas(ruta_archivo).columns)
    except Exception:
        return []


def tabla_de_consulta(ruta_archivo, tipo, parametro):
    """Devuelve (encabezado, filas) de una consulta, lista para exportar a CSV.
    tipo: "buscar", "estadisticas" o "agrupar"."""
    try:
        df = cargar_datos_pandas(ruta_archivo)
    except Exception:
        return [], []

    if tipo == "buscar":
        termino = parametro.strip().lower()
        mascara = df.astype(str).apply(
            lambda col: col.str.lower().str.strip() == termino
        ).any(axis=1)
        resultado = df[mascara].fillna("")
        return list(df.columns), resultado.values.tolist()

    if parametro not in df.columns:
        return [], []

    if tipo == "estadisticas":
        serie = pd.to_numeric(df[parametro], errors='coerce').dropna()
        if serie.empty:
            return [], []
        return ["estadistica", "valor"], [
            ["registros", len(serie)],
            ["maximo", float(serie.max())],
            ["minimo", float(serie.min())],
            ["promedio", round(float(serie.mean()), 2)],
        ]

    if tipo == "agrupar":
        conteo = df[parametro].fillna("(vacío)").value_counts()
        total = len(df)
        filas = []
        for categoria, cantidad in conteo.items():
            filas.append([categoria, int(cantidad), f"{cantidad * 100 / total:.1f}%"])
        return [parametro, "cantidad", "porcentaje"], filas

    return [], []


# ==========================================
# GRÁFICOS (Matplotlib)
# ==========================================

def grafico_estado_por_vivienda(ruta_archivo):
    """
    Gráfico 1 (Barras): Compara el estado académico al final del semestre
    según el tipo de vivienda. Devuelve un objeto Figure para PyQt5.
    """
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)

    try:
        df = cargar_datos_pandas(ruta_archivo)
        tabla = pd.crosstab(df['Housing_Status'], df['End_of_Semester_Status'])
        tabla.plot(kind='bar', ax=ax, rot=0)

        ax.set_title("Estado Académico según Tipo de Vivienda")
        ax.set_xlabel("Tipo de Vivienda (Housing Status)")
        ax.set_ylabel("Cantidad de Estudiantes")
        ax.legend(title="Estado Final")
        ax.grid(axis='y', linestyle='--', alpha=0.5)
    except Exception as e:
        ax.text(0.5, 0.5, f"Error al generar gráfico:\n{e}", ha='center', va='center')

    fig.tight_layout()
    return fig


def grafico_asistencia_gpa(ruta_archivo):
    """
    Gráfico 2 (Dispersión): Muestra la relación entre el porcentaje de
    asistencia y el promedio semestral (Sem_GPA). Devuelve un objeto Figure.
    """
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)

    try:
        df = cargar_datos_pandas(ruta_archivo).dropna(subset=['Attendance', 'Sem_GPA'])
        ax.scatter(df['Attendance'], df['Sem_GPA'], alpha=0.6, color='#1f77b4', edgecolors='none')

        ax.set_title("Relación entre Asistencia y Promedio Semestral")
        ax.set_xlabel("Asistencia (%)")
        ax.set_ylabel("Promedio Semestral (Sem_GPA)")
        ax.grid(True, linestyle='--', alpha=0.5)
    except Exception as e:
        ax.text(0.5, 0.5, f"Error al generar gráfico:\n{e}", ha='center', va='center')

    fig.tight_layout()
    return fig


