"""Komponen navigasi samping aplikasi."""
import tkinter as tk

RED = "#C62828"
WHITE = "#FFFFFF"

class Navbar(tk.Frame):
    def __init__(self, master, on_navigate):
        super().__init__(master, bg=WHITE, width=205)
        self.pack_propagate(False)
        tk.Label(self, text="J-EVENT", bg=WHITE, fg=RED,
                 font=("Segoe UI", 22, "bold")).pack(pady=(28, 3))
        tk.Label(self, text="Japanese Event in Lampung", bg=WHITE,
                 fg="#777777", font=("Segoe UI", 8)).pack(pady=(0, 28))
        for label, page in [("Beranda", "home"), ("Jelajahi Event", "explore"),
                            ("Kalender", "calendar"), ("Admin", "admin")]:
            tk.Button(self, text=label, command=lambda p=page: on_navigate(p),
                      bg=WHITE, fg="#292929", activebackground="#FCE4E4",
                      relief="flat", anchor="w", padx=24,
                      font=("Segoe UI", 10), cursor="hand2").pack(fill="x", ipady=12)
        tk.Label(self, text="J-EVENT • LAMPUNG", bg=WHITE, fg="#999999",
                 font=("Segoe UI", 8)).pack(side="bottom", pady=18)
