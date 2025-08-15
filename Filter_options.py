import sys
import os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from button import Button  # Assuming your styling class exists

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ModeSelector(QMainWindow):
    def __init__(self):
        super().__init__()

        self.bb = Button()

        self.setWindowTitle("Select Mode")
        self.setGeometry(150, 150, 400, 200)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)

        # Background GIF if needed (optional — can comment this if you don't want)
        gif_path = resource_path('bg.gif')
        self.gif_label = QLabel(self)
        self.gif_movie = QMovie(gif_path)
        self.gif_label.setMovie(self.gif_movie)
        self.gif_movie.start()

        self.gif_label.setGeometry(self.rect())
        self.gif_label.setScaledContents(True)
        self.gif_label.lower()

        # Layout for buttons
        self.button_layout = QHBoxLayout()

        # Offline Mode Button
        self.offline_mode_button = QPushButton("Offline Mode", self.central_widget)
        self.offline_mode_button.clicked.connect(self.open_offline_mode)
        self.bb.b(self.offline_mode_button)
        self.button_layout.addWidget(self.offline_mode_button)

        # Online Mode Button
        self.online_mode_button = QPushButton("Online Mode", self.central_widget)
        self.online_mode_button.clicked.connect(self.open_online_mode)
        self.bb.b(self.online_mode_button)
        self.button_layout.addWidget(self.online_mode_button)
        
        self.back_button = QPushButton("Back", self.central_widget)
        self.back_button.clicked.connect(self.go_back_to_main_form)
        self.bb.b(self.back_button)
        self.button_layout.addWidget(self.back_button)

        self.main_layout.addLayout(self.button_layout)

    def resizeEvent(self, event):
        self.gif_label.setGeometry(self.rect())
        super().resizeEvent(event)

    def open_offline_mode(self):
        from result_fetcher_app import ResultFetcherApp
        self.offline_app = ResultFetcherApp()
        self.offline_app.show()

    def open_online_mode(self):
        from result_fetcher_app2 import ResultFetcherApp
        self.online_app = ResultFetcherApp()
        self.online_app.show()
        
    def go_back_to_main_form(self):
        from main_form import MainForm
        self.main_form = MainForm()
        self.main_form.showMaximized()
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ModeSelector()
    window.showMaximized()
    sys.exit(app.exec_())
