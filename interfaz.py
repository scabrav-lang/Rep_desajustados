import sys
from PyQt5.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPushButton, QTabWidget, QTextEdit,
    QVBoxLayout, QWidget,
)
import analisis
import archivos
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
RUTA_DATASET = "estudiantes_completos.csv"


class VentanaPrincipal(QMainWindow):
    def __init__(self, on_buscar=None, on_estadisticas=None, on_agrupar=None, on_exportar_csv=None, on_cargar_graficos=None):
        super().__init__()

        # Guardamos las funciones externas que conectarán los demás integrantes
        self.on_buscar = on_buscar
        self.on_estadisticas = on_estadisticas
        self.on_agrupar = on_agrupar
        self.on_exportar_csv = on_exportar_csv
        self.on_cargar_graficos = on_cargar_graficos

        self.setWindowTitle(
            "Perseus Data — DataLab Hub | Danna Villamizar, Diego Sabogal, "
            "Julián Hernández, Sara Fontecha, Sofía Cabra"
        )
        self.resize(1050, 700)
        self.ultima_tabla = ([], [])   # (encabezado, filas) de la última consulta
        self._construir_interfaz()

    def _construir_interfaz(self):
        widget_central = QWidget()
        self.setCentralWidget(widget_central)

        layout_principal = QVBoxLayout()
        widget_central.setLayout(layout_principal)

        # Encabezado con nombre del proyecto y del grupo
        lbl_proyecto = QLabel("Perseus Data — Plataforma de Predicción de Deserción Universitaria")
        lbl_proyecto.setStyleSheet("font-size: 18px; font-weight: bold;")

        lbl_integrantes = QLabel(
            "Grupo: Danna Villamizar, Diego Sabogal, Julián Hernández, Sara Fontecha, Sofía Cabra"
        )

        layout_principal.addWidget(lbl_proyecto)
        layout_principal.addWidget(lbl_integrantes)

        # Barra superior con botón de exportar a CSV y botón de salir
        barra_acciones = QHBoxLayout()

        self.btn_exportar_csv = QPushButton("Exportar a CSV")
        self.btn_exportar_csv.clicked.connect(self._clic_exportar_csv)

        self.btn_salir = QPushButton("Salir")
        self.btn_salir.clicked.connect(self.close)

        barra_acciones.addStretch()
        barra_acciones.addWidget(self.btn_exportar_csv)
        barra_acciones.addWidget(self.btn_salir)
        layout_principal.addLayout(barra_acciones)

        # Panel de pestañas
        self.pestanas = QTabWidget()
        layout_principal.addWidget(self.pestanas)

        self._crear_pestana_consultas()
        self._crear_pestana_graficos()

        # Cargar columnas del dataset en el selector desplegable
        self.cargar_columnas(analisis.nombres_columnas(RUTA_DATASET))

    def _crear_pestana_consultas(self):
        pestana_consultas = QWidget()
        layout = QVBoxLayout()
        pestana_consultas.setLayout(layout)

        # Fila de búsqueda
        fila_busqueda = QHBoxLayout()
        self.input_busqueda = QLineEdit()
        self.input_busqueda.setPlaceholderText("Escribe un término para buscar...")
        self.btn_buscar = QPushButton("Buscar")
        self.btn_buscar.clicked.connect(self._clic_buscar)

        fila_busqueda.addWidget(QLabel("Término:"))
        fila_busqueda.addWidget(self.input_busqueda)
        fila_busqueda.addWidget(self.btn_buscar)
        layout.addLayout(fila_busqueda)

        # Fila de columna y acciones de análisis
        fila_analisis = QHBoxLayout()
        self.combo_columnas = QComboBox()
        self.btn_estadisticas = QPushButton("Estadísticas")
        self.btn_estadisticas.clicked.connect(self._clic_estadisticas)

        self.btn_agrupar = QPushButton("Agrupar por categoría")
        self.btn_agrupar.clicked.connect(self._clic_agrupar)

        fila_analisis.addWidget(QLabel("Columna:"))
        fila_analisis.addWidget(self.combo_columnas)
        fila_analisis.addWidget(self.btn_estadisticas)
        fila_analisis.addWidget(self.btn_agrupar)
        layout.addLayout(fila_analisis)

                # Fila de historial y resumen
        fila_archivos = QHBoxLayout()
        self.btn_historial = QPushButton("Ver historial")
        self.btn_historial.clicked.connect(self._clic_ver_historial)
        self.btn_resumen = QPushButton("Ver resumen")
        self.btn_resumen.clicked.connect(self._clic_ver_resumen)
        fila_archivos.addWidget(self.btn_historial)
        fila_archivos.addWidget(self.btn_resumen)
        self.btn_abrir = QPushButton("Abrir resultado guardado")
        self.btn_abrir.clicked.connect(self._clic_abrir_resultado)
        fila_archivos.addWidget(self.btn_abrir)
        fila_archivos.addStretch()
        layout.addLayout(fila_archivos)
        
        # Área visual para mostrar salidas o resultados
        self.area_resultados = QTextEdit()
        self.area_resultados.setReadOnly(True)
        self.area_resultados.setLineWrapMode(QTextEdit.NoWrap)
        self.area_resultados.setStyleSheet("font-family: Consolas, monospace;")
        self.area_resultados.setPlaceholderText("Aquí se mostrarán los resultados de las consultas...")
        layout.addWidget(self.area_resultados)

        self.pestanas.addTab(pestana_consultas, "Consultas")

    def _crear_pestana_graficos(self):
        pestana_graficos = QWidget()
        layout = QVBoxLayout()
        pestana_graficos.setLayout(layout)

        self.btn_mostrar_graficos = QPushButton("Cargar gráficos")
        self.btn_mostrar_graficos.clicked.connect(self._clic_cargar_graficos)
        layout.addWidget(self.btn_mostrar_graficos)

        # Espacio visual listo donde se incrustarán los gráficos de Matplotlib
        self.contenedor_graficos = QHBoxLayout()
        self.widget_graficos = QWidget()
        self.widget_graficos.setLayout(self.contenedor_graficos)
        layout.addWidget(self.widget_graficos)

        self.pestanas.addTab(pestana_graficos, "Gráficos")

    def cargar_columnas(self, columnas):
        """Permite poblar el selector de columnas desde fuera."""
        self.combo_columnas.clear()
        self.combo_columnas.addItems(columnas)

    def incrustar_grafico(self, canvas):
        """Agrega un widget/canvas de Matplotlib dentro del espacio de gráficos."""
        self.contenedor_graficos.addWidget(canvas)

    def _registrar_consulta(self, tipo, parametro):
        """Guarda la tabla para exportar y anota la consulta en el historial."""
        if parametro.strip() == "":
            return
        self.ultima_tabla = analisis.tabla_de_consulta(RUTA_DATASET, tipo, parametro)
        archivos.registrar_historial(f"{tipo}: {parametro}", len(self.ultima_tabla[1]))
    def _clic_buscar(self):
        termino = self.input_busqueda.text()
        if callable(self.on_buscar):
            self.on_buscar(termino)
            return
        resultado = analisis.buscar_en_dataset(RUTA_DATASET, termino)
        self.area_resultados.setPlainText(resultado)
        self._registrar_consulta("buscar", termino)

    def _clic_estadisticas(self):
        columna = self.combo_columnas.currentText()
        if callable(self.on_estadisticas):
            self.on_estadisticas(columna)
            return
        resultado = analisis.estadisticas_columna(RUTA_DATASET, columna)
        self.area_resultados.setPlainText(resultado)
        self._registrar_consulta("estadisticas", columna)

    def _clic_agrupar(self):
        columna = self.combo_columnas.currentText()
        if callable(self.on_agrupar):
            self.on_agrupar(columna)
            return
        resultado = analisis.agrupar_por_columna(RUTA_DATASET, columna)
        self.area_resultados.setPlainText(resultado)
        self._registrar_consulta("agrupar", columna)

    def _clic_exportar_csv(self):
        if callable(self.on_exportar_csv):
            self.on_exportar_csv()
            return
        encabezado, filas = self.ultima_tabla
        if len(filas) == 0:
            QMessageBox.warning(self, "Sin resultados",
                                "Primero realiza una consulta con resultados.")
            return
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Exportar resultados a CSV", "resultados.csv", "Archivos CSV (*.csv)")
        if not ruta:
            return
        guardada = archivos.exportar_csv_en_ruta(ruta, encabezado, filas)
        if guardada:
            QMessageBox.information(self, "Exportación", f"Guardado en:\n{guardada}")
        else:
            QMessageBox.critical(self, "Error", "No se pudo guardar el archivo.")

    def _clic_ver_historial(self):
        self.area_resultados.setPlainText(archivos.leer_historial())

    def _clic_ver_resumen(self):
        analisis.generar_resumen_json(RUTA_DATASET)   # lo regenera para que esté actualizado
        self.area_resultados.setPlainText(archivos.leer_resumen())
        
    def _clic_abrir_resultado(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Abrir archivo de resultados guardado", "", "Archivos CSV (*.csv)")
        if not ruta:
            return
        self.area_resultados.setPlainText(archivos.leer_csv_como_texto(ruta))
    
    def _clic_cargar_graficos(self):
        if callable(self.on_cargar_graficos):
            self.on_cargar_graficos()
            return
        # Limpia los gráficos anteriores para no duplicarlos
        while self.contenedor_graficos.count():
            item = self.contenedor_graficos.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.incrustar_grafico(FigureCanvasQTAgg(analisis.grafico_estado_por_vivienda(RUTA_DATASET)))
        self.incrustar_grafico(FigureCanvasQTAgg(analisis.grafico_asistencia_gpa(RUTA_DATASET)))


def lanzar_ventana(**callbacks):
    app = QApplication.instance()
    es_nueva = False
    if app is None:
        app = QApplication(sys.argv)
        es_nueva = True

    ventana = VentanaPrincipal(**callbacks)
    ventana.show()

    if es_nueva:
        sys.exit(app.exec_())
    return ventana
