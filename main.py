"""Titik masuk aplikasi desktop J-Event."""
import os
import tkinter as tk
from pathlib import Path
from views.app_view import JEventApp

if __name__ == "__main__":
    os.chdir(Path(__file__).parent)  # agar path data/ dan assets/ selalu benar
    root = tk.Tk()
    JEventApp(root)
    root.mainloop()
