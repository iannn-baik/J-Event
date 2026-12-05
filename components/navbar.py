"""Navigasi samping aplikasi dengan penanda menu aktif."""
import tkinter as tk
from components.theme import RED, PINK, WHITE, DARK, MUTED, font, label

MENU = [("Beranda", "home", "🏠"), ("Jelajahi Event", "explore", "🔎"),
        ("Kalender", "calendar", "📅"), ("Admin", "admin", "🔐")]


class Navbar(tk.Frame):
    """Menu navigasi samping; `on_navigate(page)` dipanggil saat menu diklik."""

    def __init__(self, master, on_navigate):
        """Bangun logo dan tombol menu."""
        super().__init__(master, bg=WHITE, width=220)
        self.pack_propagate(False)
        self.buttons, self.active = {}, None
        logo = tk.Frame(self, bg=WHITE)
        logo.pack(pady=(30, 28), padx=24, anchor="w")
        tk.Label(logo, text="祭", bg=RED, fg=WHITE, font=font(18, True), width=2).pack(side="left")
        box = tk.Frame(logo, bg=WHITE)
        box.pack(side="left", padx=10)
        label(box, "J-EVENT", 15, True, RED, WHITE).pack(anchor="w")
        label(box, "Event Jepang Lampung", 8, fg=MUTED, bg=WHITE).pack(anchor="w")
        for text, page, icon in MENU:
            btn = tk.Button(self, text=f"{icon}   {text}", command=lambda p=page: on_navigate(p),
                            bg=WHITE, fg=DARK, activebackground=PINK, activeforeground=RED,
                            relief="flat", bd=0, anchor="w", padx=24, font=font(10), cursor="hand2")
            btn.pack(fill="x", ipady=11)
            btn.bind("<Enter>", lambda e, p=page: self._paint(p, True))
            btn.bind("<Leave>", lambda e, p=page: self._paint(p))
            self.buttons[page] = btn
        label(self, "© J-EVENT • LAMPUNG", 8, fg="#AAAAAA", bg=WHITE).pack(side="bottom", pady=18)

    def _paint(self, page, hover=False):
        """Atur warna tombol menu sesuai kondisi aktif/hover."""
        on = page == self.active
        self.buttons[page].config(bg=PINK if on else ("#F5F0EC" if hover else WHITE),
                                  fg=RED if on else DARK, font=font(10, on))

    def set_active(self, page):
        """Tandai menu yang sedang aktif."""
        old, self.active = self.active, page
        for p in (old, page):
            if p:
                self._paint(p)