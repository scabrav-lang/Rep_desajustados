import csv
import json
import pandas as pd
from matplotlib.figure import Figure

def generar_resumen_json(ruta_archivo, ruta_salida="resumen.json"):
    total_registros = 0
    generos = set()
    estados_vivienda = set()
    estados_academicos = set()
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
                    
                # Calcular maximos y minimos de edad
                if 'Age' in fila and fila['Age'].isdigit():
                    edad = int(fila['Age'])
                    if edad > edad_maxima:
                        edad_maxima = edad
                    if edad < edad_minima:
                        edad_minima = edad
                        
        # Diccionario con los resultados
        resumen = {
            "Total_Estudiantes": total_registros,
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
            json.dump(resumen, archivo_json, indent=4)
            
        print(f"\n[Éxito] Archivo '{ruta_salida}' generado correctamente.")
        
    except FileNotFoundError:
        print(f"\nError: No se encontró el archivo '{ruta_archivo}'.")
        
        
def cargar_datos_pandas(ruta_archivo):
    """Carga el dataset completo usando Pandas."""
    return pd.read_csv(ruta_archivo)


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


