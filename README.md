# Perseus Data: Plataforma de Predicción de Deserción Universitaria (DataLab Hub)

## Descripción del Proyecto
Este proyecto analiza factores socioeconómicos y académicos que inciden en el rendimiento escolar y la tasa de retención estudiantil universitaria. En esta **Entrega Final (DataLab Hub)**, el sistema evoluciona hacia una aplicación de escritorio con interfaz gráfica en **PyQt5**, análisis de datos con **Pandas** y visualización estadística incrustada con **Matplotlib**, manteniendo la separación estricta entre la capa visual y la lógica de negocio.

## Integrantes
- Danna Villamizar
- Diego Sabogal
- Julián Hernández
- Sara Fontecha
- Sofía Cabra

## Preguntas de Investigación
1. ¿Cuál es la relación entre las horas trabajadas a la semana y el promedio académico del estudiante?
2. ¿Cómo influye el estrés financiero en la deserción universitaria durante los primeros semestres?
3. ¿Existe una diferencia en el rendimiento académico entre estudiantes de primera generación universitaria y los demás?

## Estructura Modular del Repositorio
El código se encuentra dividido en módulos especializados según su responsabilidad:

- `main.py`: Punto de entrada único de la aplicación. Inicia la ventana gráfica del Hub.
- `interfaz.py`: Capa de presentación en PyQt5. Contiene las pestañas de Consultas y Gráficos, los controles de usuario y la conexión directa con los módulos de análisis y archivos.
- `analisis.py`: Módulo de procesamiento de datos con Pandas, consultas estadísticas y generación de visualizaciones (`Figure` de Matplotlib) y resumen inicial (`resumen.json`).
- `archivos.py`: Módulo encargado de la persistencia de auditoría (`historial.csv`), exportación de resultados a CSV y lectura de archivos guardados.
- `Guardar_buscar.py`: Módulo heredado de utilidades de lectura/escritura CSV y JSON.
- `estudiante_50.csv` / `estudiantes_completo.csv`: Datasets con registros socioeconómicos y académicos de los estudiantes.

## Requisitos e Instalación
1. Asegúrate de tener instalado **Python 3.8 o superior**.
2. Instala las dependencias externas necesarias ejecutando en la terminal:
   ```bash
   pip install PyQt5 pandas matplotlib
