"""Kartu event dan helper untuk memuat gambar."""
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk


def load_image(path, size):
    """Memuat gambar sebagai PhotoImage, atau None jika tidak ada/gagal."""
    try:
        if path and Path(path).exists():
            img = Image.open(path)
            img.thumbnail(size)
            return ImageTk.PhotoImage(img)
    except Exception:
        pass
    return None


class EventCard(tk.Frame):
    def __init__(self, master, event, on_detail=None):
        super().__init__(master, bg="white", padx=15, pady=12,
                         highlightbackground="#EAEAEA", highlightthickness=1)
        self.img = load_image(event.get("poster"), (130, 100))
        if self.img:
            tk.Label(self, image=self.img, bg="white").pack(side="left", padx=(0, 15))
        box = tk.Frame(self, bg="white")
        box.pack(side="left", fill="both", expand=True)
        tk.Label(box, text=event.get("nama", "-"), bg="white", fg="#292929",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        info = " • ".join(event.get(k) or "-" for k in ("tanggal", "lokasi", "kategori"))
        tk.Label(box, text=info, bg="white", fg="#777777",
                 font=("Segoe UI", 9)).pack(anchor="w", pady=5)
        if on_detail:
            tk.Button(box, text="Lihat detail", command=lambda: on_detail(event),
                      bg="#C62828", fg="white", relief="flat", padx=12, pady=5).pack(anchor="w")
