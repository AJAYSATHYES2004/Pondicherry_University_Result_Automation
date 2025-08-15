import sys
import os
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QTextEdit, QMessageBox, QScrollArea, QFileDialog)
from PyQt5.QtCore import Qt
from auto_print import AutoPrint
from check_word import WordChecker
from PyPDF2 import PdfMerger

class ResultFetcherApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Result Fetcher")
        self.setGeometry(100, 100, 800, 600)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.input_layout = QHBoxLayout()
        self.register_label = QLabel("Register No:")
        self.register_input = QLineEdit()
        self.semester_label = QLabel("Semester:")
        self.semester_input = QLineEdit()
        self.students_label = QLabel("Number of Students:")
        self.students_input = QLineEdit()

        self.input_layout.addWidget(self.register_label)
        self.input_layout.addWidget(self.register_input)
        self.input_layout.addWidget(self.semester_label)
        self.input_layout.addWidget(self.semester_input)
        self.input_layout.addWidget(self.students_label)
        self.input_layout.addWidget(self.students_input)
        self.layout.addLayout(self.input_layout)

        self.button_layout = QHBoxLayout()
        self.button_layout.setAlignment(Qt.AlignCenter)

        self.arrear_button = QPushButton("Generate Arrear List")
        self.arrear_button.clicked.connect(self.generate_arrear_list)
        self.button_layout.addWidget(self.arrear_button)

        self.all_clear_button = QPushButton("Generate All Clear List")
        self.all_clear_button.clicked.connect(self.generate_all_clear_list)
        self.button_layout.addWidget(self.all_clear_button)

        self.merge_button = QPushButton("Merge PDFs")
        self.merge_button.clicked.connect(self.merge_pdfs)
        self.button_layout.addWidget(self.merge_button)

        self.clear_button = QPushButton("Clear")
        self.clear_button.clicked.connect(self.clear_all)
        self.button_layout.addWidget(self.clear_button)

        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self.stop_program)
        self.button_layout.addWidget(self.stop_button)

        self.layout.addLayout(self.button_layout)

        self.result_area = QTextEdit()
        self.result_area.setReadOnly(True)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.result_area)
        self.layout.addWidget(self.scroll_area)

        self.save_folder = None

    def sem(self, semester):
        sem_dict = {1: "a", 2: "b", 3: "c", 4: "d", 5: "e", 6: "f"}
        return sem_dict.get(semester, None)

    def fetch_results(self, check_fail):
        link = "https://exam.pondiuni.edu.in/results/result.php?r="
        R_no = self.register_input.text()
        semester = int(self.semester_input.text())
        c = self.sem(semester)
        if c is None:
            QMessageBox.critical(self, "Error", "Invalid semester")
            return

        if not self.save_folder:
            self.save_folder = QFileDialog.getExistingDirectory(self, "Select Folder to Save PDFs")
            if not self.save_folder:
                QMessageBox.information(self, "Info", "No folder selected, operation canceled.")
                return

        last = "&e=" + c.capitalize()
        t_student = int(self.students_input.text())
        pre = R_no[:6]
        suf = int(R_no[6:])
        urls = [link + pre + str(suf + i).zfill(2) + last for i in range(t_student)]

        results_text = ""
        auto_print = AutoPrint(self.save_folder)
        n = 1

        try:
            word_checker = WordChecker()

            for url in urls:
                page_html = word_checker.get_webpage_source(url)
                status = word_checker.check_result_status(page_html)

                if status == 'invalid':
                    results_text += f"Skipping {url} — Invalid Register number / No Results found.\n"
                elif check_fail and status == 'fail':
                    auto_print.auto_print(url, n)
                    results_text += f"Printed (Arrear): {url}\n"
                    n += 1
                elif not check_fail and status == 'pass':
                    auto_print.auto_print(url, n)
                    results_text += f"Printed (All Clear): {url}\n"
                    n += 1
                else:
                    results_text += f"Skipping {url} — Not matching criteria.\n"

            word_checker.close_driver()
            self.result_area.setPlainText(results_text)

        except requests.exceptions.RequestException:
            QMessageBox.critical(self, "Error", "Network issue detected. Continuing program execution.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An unexpected error occurred: {e}.")

    def generate_arrear_list(self):
        self.fetch_results(check_fail=True)

    def generate_all_clear_list(self):
        self.fetch_results(check_fail=False)

    def merge_pdfs(self):
        if not self.save_folder:
            QMessageBox.information(self, "Info", "No folder selected, operation canceled.")
            return

        output_folder = QFileDialog.getExistingDirectory(self, "Select Folder to Save Merged PDF")
        if output_folder:
            output_file_path = os.path.join(output_folder, "merged_result.pdf")
            try:
                pdf_merger = PdfMerger()
                for root, _, files in os.walk(self.save_folder):
                    for file in sorted(files):
                        if file.endswith('.pdf'):
                            pdf_merger.append(os.path.join(root, file))
                with open(output_file_path, 'wb') as output_file:
                    pdf_merger.write(output_file)
                pdf_merger.close()
                QMessageBox.information(self, "Merged", "PDFs merged successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"An error occurred while merging PDFs: {e}")
        else:
            QMessageBox.information(self, "Info", "PDF merging canceled.")

    def clear_all(self):
        self.register_input.clear()
        self.semester_input.clear()
        self.students_input.clear()
        self.result_area.clear()
        self.save_folder = None

    def stop_program(self):
        QApplication.quit()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ResultFetcherApp()
    window.show()
    sys.exit(app.exec_())
