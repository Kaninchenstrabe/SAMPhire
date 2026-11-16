from PyQt5.QtGui import QIntValidator
from PyQt5.QtWidgets import *
from pathlib import Path
from Hlib_files.sort import Hsort
import numpy
import pandas as pd
import matplotlib.pyplot as plt

### OBIEKT WALIDOWANIA TABELKI
class IntValidationDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.positive_validator = QIntValidator(1, 2147483647, self)
        self.any_integer_validator = QIntValidator(-2147483648, 2147483647, self)
    def createEditor(self, parent, option, index):
        editor = super().createEditor(parent, option, index)
        col = index.column()
        if col in (0, 1):
            editor.setValidator(self.positive_validator)
        elif col in (2, 3):
            editor.setValidator(self.any_integer_validator)
        return editor
### OBIEKT PORÓWNYWANIA FUNKCJI I POPUPA DO TEGO SŁUŻĄCEGO
class Hcomp:
    def __init__(self):
        super().__init__()
        self.Main = QWidget()
        self.Main.setGeometry(1000, 100, 678, 362)
        self.Main.setWindowTitle("Comparison configuration")
        self.Layouts={"Main": QGridLayout(), "Checkbox":QVBoxLayout()}
        self.CheckBoxes={"Layout":QVBoxLayout(), "Widgets":[], "Data":[], "Algos":[]}
        self.Algorithms=[]
        self.parameters={"Rounds":[], "Length":[], "Min":[], "Max":[]}
        self.algo_runtimes={}
        self.algo_grades={}
    ### Przeskanuj folder (ścieżka tego pliku)/Algorithms i wypisz nazwy wszystkich plików znajdujących się tam
        for file in sorted((Path(__file__).resolve().parent / "Algorithms").glob("*.py")):
            filename = list(file.name[:-3])
            for i in range(len(filename)):
                if filename[i] == '_' and 0 < i < len(filename) - 1:
                    filename.pop(i)
                    filename.insert(i, " ")
            filename = ''.join(filename)
        ### Dodaj nazwę każdego pliku jako check box i dodatkowych listach
            self.CheckBoxes["Widgets"].append(QCheckBox(text=filename))
            self.CheckBoxes["Data"].append(False)
            self.CheckBoxes["Algos"].append(file.name[:-3])
        ### Połącz każdy checkbox z funkcją zbierającą dane z checkboxa
        for i in range(len(self.CheckBoxes["Widgets"])):
            self.CheckBoxes["Widgets"][i].stateChanged.connect(self.check_change)
        ### Konfiguracja checkboxów na layoucie
        self.label=QLabel("\nPick which algorithms are going to be measured")
        self.label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.CheckBoxes["Layout"].addWidget(self.label)
        for checkbox in self.CheckBoxes["Widgets"]:
            self.CheckBoxes["Layout"].addWidget(checkbox)
        self.CheckBoxes["Layout"].addStretch(1)
        self.Layouts["Main"].addLayout(self.CheckBoxes["Layout"], 0, 0)
        ### Konfiguracja reszty layoutu
        self.Go = QPushButton("Begin measuring")
        self.Go.clicked.connect(self.comp_run)
        self.Go.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        self.Layouts["Main"].addWidget(self.Go, 1, 0)
        ### Stwórz tabelkę
        self.table = QTableWidget()
        self.table.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        ### Połączenie tabelki z obiektem funkcji walidującym dane na bieżąco
        delegate = IntValidationDelegate(self.table)
        self.table.setItemDelegate(delegate)
        self.table.cellChanged.connect(self.validate_dependent_columns)
        ### Konfiguracja reszty tabelki i dodanie jej do layoutu
        self.table.setRowCount(10)
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Rounds", "Dataset\nlength", "Min", "Max"])
        self.Layouts["Main"].addWidget(self.table, 0, 1, 0, 2)
        self.Main.setLayout(self.Layouts["Main"])
    ### Funkcja poprawiająca, żeby max było zawsze większe od min
    def validate_dependent_columns(self, row, column):
        if column in (2, 3):
            item3 = self.table.item(row, 2)
            item4 = self.table.item(row, 3)

            if item3 and item3.text() and item4 and item4.text():
                try:
                    val3 = int(item3.text())
                    val4 = int(item4.text())

                    if val4 <= val3:
                        self.blockSignals(True)
                        corrected_val = val3 + 1
                        self.table.setItem(
                            row, 3, QTableWidgetItem(str(corrected_val))
                        )

                        self.blockSignals(False)

                        QMessageBox.warning(
                            self,
                            "Error",
                            f"Row {row + 1}: Column 'Max' must be greater then 'Min'.\n"
                            f"Automatically correcting 'Max' to {corrected_val}.",
                        )
                except ValueError:
                    pass
    ### Funkcja zmiany reagująca na zmianę stanu dowolnego checkboxa
    def check_change(self):
        sender = self.sender()
        i=self.CheckBoxes["Widgets"].index(sender)
        self.CheckBoxes["Data"][i]= not(self.CheckBoxes["Data"][i])
    ### Funkcja pobierająca dane z tabelki i konwertująca je na słownik
    def table_read(self):
        for i in range(4):
            for j in range(10):
                item = self.table.item(j,i)
                if item is not None:
                    try:
                        value = int(item.text())
                        match i:
                            case 0:
                                self.parameters["Rounds"].append(value)
                            case 1:
                                self.parameters["Length"].append(value)
                            case 2:
                                self.parameters["Min"].append(value)
                            case 3:
                                self.parameters["Max"].append(value)

                    except ValueError:
                        QMessageBox.warning(self, "Error", "Invalid data")
    ### Funkcja uruchamijąca porównanie
    def comp_run(self):
        self.Main.close()
        if sum(self.CheckBoxes["Data"]) == 0:
            QMessageBox.warning(self, "Error", "No sorting algorithm was picked")
        else:
            self.algo_runtimes={}
            self.table_read()
            stages=len(self.parameters["Rounds"])
            for k in range(stages):#
                for i in range(self.parameters["Rounds"][k]):
                    if self.parameters["Rounds"][k] != (0 or None) or self.parameters["Length"][k] != (0 or None):
                        random = numpy.random.randint(self.parameters["Min"][k], self.parameters["Max"][k],size=self.parameters["Length"][k], dtype=int)
                        for n in range(len(self.CheckBoxes["Data"])):
                            if self.CheckBoxes["Data"][n]:
                                temp = Hsort(self.CheckBoxes["Algos"][n])
                                ### Dla każdego zaznaczonego algorytmy załaduj mu aktualną wersję losowych danych,
                                ### posortuj, sprawdź czy jest posortowane
                                self.Algorithms.append(temp)
                                self.Algorithms[-1].load_algorithms()
                                self.Algorithms[-1].load_data(random)
                                time=self.Algorithms[-1].sort()
                                grade = self.Algorithms[-1].check_sort()
                                ### Przenoszenie danych do innej, uporządkowanej tabeli
                                if self.CheckBoxes["Algos"][n] not in self.algo_runtimes:
                                    self.algo_runtimes.update({self.CheckBoxes["Algos"][n]: [[] for _ in range(stages)]})
                                    self.algo_grades.update({self.CheckBoxes["Algos"][n]: [[] for _ in range(stages)]})
                                self.algo_runtimes[self.CheckBoxes["Algos"][n]][k].append(round(time,2))
                                self.algo_grades[self.CheckBoxes["Algos"][n]][k].append(grade)

                self.comp_analyze()
            self.comp_show()
    ### Funkcja do liczenia średnich
    def comp_analyze(self):
        self.avg={"Time":{}, "Grade":{}}
        for name, all_times in self.algo_runtimes.items():
            self.avg["Time"][name] = []
            for index, times in enumerate(all_times):
                print(f"{index}, {times}")
                self.avg["Time"][name].append(sum(times)/max(1,len(times)))
        for name, all_grades in self.algo_grades.items():
            self.avg["Grade"][name] = []
            for index, grades in enumerate(all_grades):
                print(f"{index}, {grades}")
                self.avg["Grade"][name].append(sum(grades)/max(1,len(grades)))
        print(self.avg)
    ### Funkcja wywołująca pojawienie się okna
    def comp_set(self):
        self.Main.show()
        print("Settings")
    ### Wywołanie wykresu w MatPlotLib
    def comp_show(self):
        try:
            df = pd.DataFrame(self.avg["Time"], index=self.parameters["Length"])
            df = df.sort_index()
            ax = df.plot(marker='o', title='Average sorting time', logy=True, logx=True)
            ax.set_ylabel('Time (log scale)')
            ax.set_xlabel('Dataset length (log scale)')
            ax.legend(title='Algorithm')
            ax.grid(True, which='both', alpha=0.3)
        except AttributeError:
            QMessageBox.warning(self, "Error", "Comparison not configured")
        plt.show()
