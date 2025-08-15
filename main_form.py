import sys
import os
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from button import Button
from overall import Overalldata
from result_app import ResultApp
from Filter_options import ModeSelector
from folder_selector_app import FolderSelectorApp

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS  # PyInstaller temporary folder
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class Worker(QThread):
    result_ready = pyqtSignal(str)  # Signal to send results back to the GUI

    def run(self):
        import time
        time.sleep(5)  # Simulate long-running process
        self.result_ready.emit("Result analysis completed!")  # Emit signal when done

class MainForm(QMainWindow):

    def __init__(self):
        super().__init__()

        self.bb = Button()

        self.setWindowTitle("EXAM RESULT AUTOMATION ENGINE")
        self.setGeometry(100, 100, 600, 400)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        # Load the GIF background using resource_path to work in EXE too
        gif_path = resource_path('bg.gif')
        self.gif_label = QLabel(self)
        self.gif_movie = QMovie(gif_path)
        self.gif_label.setMovie(self.gif_movie)
        self.gif_movie.start()

        self.gif_label.setGeometry(self.rect())
        self.gif_label.setScaledContents(True)
        self.gif_label.lower()

        # Buttons
        self.print_results_button = QPushButton("Print the Results", self.central_widget)
        self.print_results_button.clicked.connect(self.open_print_results)
        self.bb.b(self.print_results_button)

        self.filter_results_button = QPushButton("Filter the Results", self.central_widget)
        self.filter_results_button.clicked.connect(self.open_filter_results)
        self.bb.b(self.filter_results_button)

        self.merge_pdfs_button = QPushButton("Merging PDFs", self.central_widget)
        self.merge_pdfs_button.clicked.connect(self.open_merge_pdfs)
        self.bb.b(self.merge_pdfs_button)

        self.result_analysis_button = QPushButton("RESULT ANALYSIS", self.central_widget)
        self.result_analysis_button.clicked.connect(self.start_result_analysis)
        self.bb.b(self.result_analysis_button)

        self.update_button_positions()

    def resizeEvent(self, event):
        self.gif_label.setGeometry(self.rect())
        self.update_button_positions()
        super().resizeEvent(event)

    def update_button_positions(self):
        widget_width = self.central_widget.width()
        widget_height = self.central_widget.height()

        button_width = self.print_results_button.width()
        button_height = self.print_results_button.height()

        button_spacing = 20
        total_width = 4 * button_width + 3 * button_spacing
        x_start = (widget_width - total_width) // 2
        y_position = (widget_height - button_height) // 2 + 30

        self.print_results_button.move(x_start, y_position)
        self.filter_results_button.move(x_start + button_width + button_spacing, y_position)
        self.merge_pdfs_button.move(x_start + 2 * (button_width + button_spacing), y_position)
        self.result_analysis_button.move(x_start + 3 * (button_width + button_spacing), y_position)

    def open_print_results(self):
        self.result_app = ResultApp()
        self.result_app.show()

    def open_filter_results(self):
        self.result_fetcher_app = ModeSelector()
        self.result_fetcher_app.show()
        self.hide()
        self.result_fetcher_app.showMaximized()


    def open_merge_pdfs(self):
        self.folder_selector_app = FolderSelectorApp()
        self.folder_selector_app.show()

    def start_result_analysis(self):
        self.worker = Worker()
        self.worker.result_ready.connect(self.show_result_analysis_message)
        self.worker.start()

    def show_result_analysis_message(self, message):
        QMessageBox.information(self, "Analysis Result", message)
        self.result_analysis_app = Overalldata()
        self.hide()
        self.result_analysis_app.showMaximized()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = MainForm()
    main_window.showMaximized()
    sys.exit(app.exec_())
