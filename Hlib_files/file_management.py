import os
import sys
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QDesktopServices
import json
class Hfiles:


    def file_exit(self):
        os._exit(0)
    def program_manual(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pdf_name=("Instrukcja_do_SAMPhire.pdf")
        pdf_path = os.path.join(base_dir, pdf_name)

        if os.path.exists(pdf_path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(pdf_path))
        else:
            print(f"Błąd: Brak pliku instrukcji (Manual.pdf) w {pdf_path}")
    def program_source(self):
        QDesktopServices.openUrl(QUrl("https://github.com/Kaninchenstrabe/SAMPhire"))
    def about(self):
        print("About")