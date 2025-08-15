import sys
import os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from button import Button  # Make sure this import is correct and no circular imports

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class Overalldata(QMainWindow):
    
    def __init__(self):
        super().__init__()

        self.bb = Button()
        
        self.setWindowTitle("EXAM RESULT AUTOMATION ENGINE")
        self.setGeometry(100, 100, 600, 400)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)

        # Load the GIF using resource_path to work with PyInstaller
        gif_path = resource_path('bg.gif')
        self.gif_label = QLabel(self)
        self.gif_movie = QMovie(gif_path)
        self.gif_label.setMovie(self.gif_movie)
        self.gif_movie.start()

        self.gif_label.setGeometry(self.rect())
        self.gif_label.setScaledContents(True)
        self.gif_label.lower()

        self.main_layout.addStretch(1)  # Push buttons vertically centered

        # Buttons layout
        self.button_layout = QHBoxLayout()

        # Extract Excel Button
        self.extract_excel_button = QPushButton("Extract Excel", self.central_widget)
        self.extract_excel_button.clicked.connect(self.open_extract_excel)
        self.bb.b(self.extract_excel_button)
        self.button_layout.addWidget(self.extract_excel_button)

        # Combine Excel Button
        self.combine_excel_button = QPushButton("Combine Excel", self.central_widget)
        self.combine_excel_button.clicked.connect(self.open_combine_excel)
        self.bb.b(self.combine_excel_button)
        self.button_layout.addWidget(self.combine_excel_button)

        # Calculate CGPA Button
        self.calculate_cgpa_button = QPushButton("Calculate CGPA", self.central_widget)
        self.calculate_cgpa_button.clicked.connect(self.open_calculate_cgpa)
        self.bb.b(self.calculate_cgpa_button)
        self.button_layout.addWidget(self.calculate_cgpa_button)

        # Back Button
        self.back_button = QPushButton("Back", self.central_widget)
        self.back_button.clicked.connect(self.go_back_to_main_form)
        self.bb.b(self.back_button)
        self.button_layout.addWidget(self.back_button)

        # Exit Button
        self.exit_button = QPushButton("Exit", self.central_widget)
        self.exit_button.clicked.connect(self.close_application)
        self.bb.b(self.exit_button)
        self.button_layout.addWidget(self.exit_button)

        self.main_layout.addLayout(self.button_layout)
        self.main_layout.addStretch(1)

    def resizeEvent(self, event):
        self.gif_label.setGeometry(self.rect())
        super().resizeEvent(event)

    def open_extract_excel(self):
        from excel_extracter import Extract
        self.result_app = Extract()
        self.result_app.show()
        
    def open_combine_excel(self):
        from excel_combine import ExcelCombiner
        self.result_fetcher_app = ExcelCombiner()
        self.result_fetcher_app.show()
        
    def open_calculate_cgpa(self):
        from calculate_CGPA import CGPAApp
        self.folder_selector_app = CGPAApp()
        self.folder_selector_app.show()
        
    def close_application(self):
        self.close()

    def go_back_to_main_form(self):
        from main_form import MainForm
        self.main_form = MainForm()
        self.main_form.showMaximized()
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = Overalldata()
    main_window.showMaximized()
    sys.exit(app.exec_())
