import sys
import os
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (
    QApplication, QWidget, QFileDialog, QLabel, QPushButton,
    QListWidget, QHBoxLayout, QVBoxLayout, QMenuBar, QAction, QMainWindow
)
from PyQt5.QtGui import QPixmap, QImage, QKeySequence
from PyQt5.QtCore import Qt
from PIL import Image, ImageEnhance

class ImageEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.workdir = ''
        self.image = None
        self.pixmap = None
        self.current_image_path = None
        self.zoom_factor = 1.0
        # Establece el icono según el sistema operativo
        if sys.platform == "darwin":
            self.setWindowIcon(QIcon("LoveImage.icns"))
        else:
            self.setWindowIcon(QIcon("LoveImage.png"))
        self.initUI()

    def initUI(self):
        self.resize(800, 500)
        self.setWindowTitle('Editor simple')

        # Detecta sistema operativo
        is_mac = sys.platform == "darwin"

        # --- Topbar estilo macOS ---
        menubar = self.menuBar()
        archivo_menu = menubar.addMenu("Archivo")
        editar_menu = menubar.addMenu("Editar")
        ver_menu = menubar.addMenu("Ver")
        ayuda_menu = menubar.addMenu("Ayuda")  # NUEVO MENÚ

        # Acciones Archivo
        abrir_action = QAction("Abrir carpeta", self)
        abrir_action.triggered.connect(self.showFilenamesList)
        abrir_action.setShortcut(QKeySequence("Meta+O" if is_mac else "Ctrl+O"))  # ⌘O o Ctrl+O

        guardar_action = QAction("Guardar", self)
        guardar_action.triggered.connect(self.guardarImagen)
        guardar_action.setShortcut(QKeySequence("Meta+S" if is_mac else "Ctrl+S"))  # ⌘S o Ctrl+S

        archivo_menu.addAction(abrir_action)
        archivo_menu.addAction(guardar_action)

        # Acciones Editar
        rotar_izq_action = QAction("Rotar Izquierda", self)
        rotar_izq_action.triggered.connect(self.rotateLeft)
        rotar_izq_action.setShortcut(QKeySequence("Meta+L" if is_mac else "Ctrl+L"))  # ⌘L o Ctrl+L

        rotar_der_action = QAction("Rotar Derecha", self)
        rotar_der_action.triggered.connect(self.rotateRight)
        rotar_der_action.setShortcut(QKeySequence("Meta+R" if is_mac else "Ctrl+R"))  # ⌘R o Ctrl+R

        reflejo_action = QAction("Reflejar", self)
        reflejo_action.triggered.connect(self.flipImage)
        reflejo_action.setShortcut(QKeySequence("Meta+F" if is_mac else "Ctrl+F"))  # ⌘F o Ctrl+F

        nitidez_action = QAction("Nitidez", self)
        nitidez_action.triggered.connect(self.sharpImage)
        nitidez_action.setShortcut(QKeySequence("Meta+N" if is_mac else "Ctrl+N"))  # ⌘N o Ctrl+N

        bn_action = QAction("Blanco y Negro", self)
        bn_action.triggered.connect(self.convertToBW)
        bn_action.setShortcut(QKeySequence("Meta+B" if is_mac else "Ctrl+B"))  # ⌘B o Ctrl+B

        editar_menu.addAction(rotar_izq_action)
        editar_menu.addAction(rotar_der_action)
        editar_menu.addAction(reflejo_action)
        editar_menu.addAction(nitidez_action)
        editar_menu.addAction(bn_action)

        # Acciones Ver
        zoom_in_action = QAction("Zoom +", self)
        zoom_in_action.triggered.connect(self.zoomIn)
        zoom_in_action.setShortcut(QKeySequence("Meta++" if is_mac else "Ctrl++"))  # ⌘+ o Ctrl++

        zoom_out_action = QAction("Zoom -", self)
        zoom_out_action.triggered.connect(self.zoomOut)
        zoom_out_action.setShortcut(QKeySequence("Meta+-" if is_mac else "Ctrl+-"))  # ⌘- o Ctrl-

        ver_menu.addAction(zoom_in_action)
        ver_menu.addAction(zoom_out_action)

        # Acción Ayuda
        ayuda_action = QAction("Acerca de", self)
        ayuda_action.setShortcut(QKeySequence("F1"))
        ayuda_action.triggered.connect(self.mostrarAyuda)
        ayuda_menu.addAction(ayuda_action)

        # --- Widgets principales ---
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.lb_image = QLabel("Imagen")
        self.lb_image.setAlignment(Qt.AlignCenter)
        self.lb_image.setFixedSize(600, 400)

        self.btn_dir = QPushButton("Carpeta")
        self.lw_files = QListWidget()

        self.btn_left = QPushButton("Izquierda")
        self.btn_right = QPushButton("Derecha")
        self.btn_flip = QPushButton("Reflejo")
        self.btn_sharp = QPushButton("Nitidez")
        self.btn_bw = QPushButton("B/N")
        self.btn_save = QPushButton("Guardar")
        self.btn_save.setStyleSheet("background-color: #007AFF; color: white; border-radius: 5px; padding: 2px;")
        self.btn_zoom_in = QPushButton("Zoom +")
        self.btn_zoom_out = QPushButton("Zoom -")

        nav_bar = QHBoxLayout()
        nav_bar.addWidget(self.btn_left)
        nav_bar.addWidget(self.btn_right)
        nav_bar.addWidget(self.btn_flip)
        nav_bar.addWidget(self.btn_sharp)
        nav_bar.addWidget(self.btn_bw)
        nav_bar.addWidget(self.btn_save)
        
        row = QHBoxLayout()
        col1 = QVBoxLayout()
        col2 = QVBoxLayout()

        col1.addWidget(self.btn_dir)
        col1.addWidget(self.lw_files)

        col2.addWidget(self.lb_image)
        col2.addLayout(nav_bar)

        row_tools = QHBoxLayout()
        row_tools.addWidget(self.btn_zoom_in)
        row_tools.addWidget(self.btn_zoom_out)
        col2.addLayout(row_tools)

        row.addLayout(col1, 20)
        row.addLayout(col2, 80)

        central_widget.setLayout(row)

        # Conexiones de botones
        self.btn_dir.clicked.connect(self.showFilenamesList)
        self.lw_files.currentRowChanged.connect(self.showImage)
        self.btn_left.clicked.connect(self.rotateLeft)
        self.btn_right.clicked.connect(self.rotateRight)
        self.btn_flip.clicked.connect(self.flipImage)
        self.btn_sharp.clicked.connect(self.sharpImage)
        self.btn_bw.clicked.connect(self.convertToBW)
        self.btn_save.clicked.connect(self.guardarImagen)
        self.btn_zoom_in.clicked.connect(self.zoomIn)
        self.btn_zoom_out.clicked.connect(self.zoomOut)

    def filter(self, files, extensions):
        return [f for f in files for ext in extensions if f.lower().endswith(ext)]

    def showFilenamesList(self):
        self.workdir = QFileDialog.getExistingDirectory()
        if self.workdir:
            extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
            filenames = self.filter(os.listdir(self.workdir), extensions)
            self.lw_files.clear()
            self.lw_files.addItems(filenames)

    def showImage(self):
        if not self.workdir:
            return

        filename = self.lw_files.currentItem()
        if filename:
            full_path = os.path.join(self.workdir, filename.text())
            image = Image.open(full_path)
            self.image = image
            self.pixmap = QPixmap(full_path)
            self.current_image_path = full_path
            self.zoom_factor = 1.0
            if not self.pixmap.isNull():
                self.updateImage()
            else:
                self.lb_image.setText("No se pudo cargar la imagen")

    def zoomIn(self):
        self.zoom_factor *= 1.2
        self.updateImage()

    def zoomOut(self):
        self.zoom_factor /= 1.2
        self.updateImage()

    def guardarImagen(self):
        if self.image and self.current_image_path:
            self.image.save(self.current_image_path)

    def rotateLeft(self):
        if self.image:
            self.image = self.image.rotate(90, expand=True)
            self.updateImage()

    def rotateRight(self):
        if self.image:
            self.image = self.image.rotate(-90, expand=True)
            self.updateImage()

    def flipImage(self):
        if self.image:
            self.image = self.image.transpose(Image.FLIP_LEFT_RIGHT)
            self.updateImage()

    def sharpImage(self):
        if self.image:
            enhancer = ImageEnhance.Sharpness(self.image)
            self.image = enhancer.enhance(2.0)  
            self.updateImage()

    def convertToBW(self):
        if self.image:
            self.image = self.image.convert("L") 
            self.updateImage()

    def updateImage(self):
        if self.image:
            if self.image.mode == "RGB":
                fmt = QImage.Format_RGB888
                bytes_per_line = self.image.width * 3
                data = self.image.tobytes()
            elif self.image.mode == "L":
                fmt = QImage.Format_Grayscale8
                bytes_per_line = self.image.width
                data = self.image.tobytes()
            else:
                img = self.image.convert("RGB")
                fmt = QImage.Format_RGB888
                bytes_per_line = img.width * 3
                data = img.tobytes()
            qim = QImage(data, self.image.width, self.image.height, bytes_per_line, fmt)
            self.pixmap = QPixmap.fromImage(qim)
            w = int(self.lb_image.width() * self.zoom_factor)
            h = int(self.lb_image.height() * self.zoom_factor)
            pixmap = self.pixmap.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.lb_image.setPixmap(pixmap)

    def mostrarAyuda(self):
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            "Ayuda",
            "Editor simple de imágenes\n\n"
            "Atajos principales:\n"
            "⌘/Ctrl+O: Abrir carpeta\n"
            "⌘/Ctrl+S: Guardar\n"
            "⌘/Ctrl+L: Rotar Izquierda\n"
            "⌘/Ctrl+R: Rotar Derecha\n"
            "⌘/Ctrl+F: Reflejar\n"
            "⌘/Ctrl+N: Nitidez\n"
            "⌘/Ctrl+B: Blanco y Negro\n"
            "⌘/Ctrl++: Zoom +\n"
            "⌘/Ctrl+-: Zoom -\n"
            "\nSelecciona una imagen y usa los botones o atajos para editar."
        )

if __name__ == '__main__':
    app = QApplication([])
    editor = ImageEditor()
    editor.show()
    app.exec()
    
