import time

import pyqtgraph
from Hlib_files.Algorithms.Selection import main as selection
from Hlib_files.Algorithms.Techniques import main as techniques
from Hlib_files.Algorithms.Built_in import main as built_in
from PyQt5.QtWidgets import *
import importlib.util
from pathlib import Path
class Hsort:
    def __init__(self, type):
        self.data={"Unsorted":[], "Sorted":[], "Time":[]}
        self.type=type
        self.algorithms={}
        self.faults=[]
    def load_data(self, data):
        self.data["Unsorted"]=data
    ### Funkcja tworząca listę funkcji za pośrednictwem nazw plików w podfolderze algorithms
    def load_algorithms(self):
        self.dir = Path(__file__).parent
        for file in sorted((self.dir / "Algorithms").glob("*.py")):
            spec = importlib.util.spec_from_file_location(file.stem, file)
            module=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.algorithms.update({module.__name__:module})
    ### Posortuj i zmierz czas sortowania
    def sort(self):
        start = time.perf_counter()
        self.data["Sorted"]=self.algorithms[self.type].main(self.data["Unsorted"].copy())
        koniec = time.perf_counter()
        t = (koniec - start)*10**6
        self.data["Time"].append(t)
        return t
    ### Sprawdź czy są dobrze posortowane
    def check_sort(self):
        self.faults=[]
        for i in range(1,len(self.data["Sorted"])):
            if self.data["Sorted"][i-1]>self.data["Sorted"][i]:
                self.faults.append(i)
        if len(self.faults) == 0:
            return 1
        else:
            return 0
### Funkcja aktualizująca wykresy słupkowe danych wejściowych/wyjściowych
def visualize_fun(self, prompt):
        x = []
        x.append([i for i in range(len(self.tab[prompt]))])
        self.graphs["Plot"][prompt].clear()
        self.graphs["Plot"][prompt].addItem(pyqtgraph.BarGraphItem(x=x, height=self.tab[prompt], width=1, brush='#000000'))