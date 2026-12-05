"""Tema (warna, font) dan widget bantu yang dipakai bersama di seluruh aplikasi."""
import tkinter as tk                              # library GUI bawaan Python
from datetime import datetime                     # parsing tanggal untuk format tampilan
from pathlib import Path                          # pengecekan keberadaan file gambar
from PIL import Image, ImageOps, ImageTk          # Pillow: membuka, memotong, dan menampilkan gambar

RED, DARK_RED, PINK = "#C62828", "#8E1B1B", "#FCE4E4"
BG, WHITE, DARK, MUTED, LINE = "#F6F3F0", "#FFFFFF", "#222222", "#7A7A7A", "#E7E2DD"
STATUS_COLOR = {"Mendatang": "#1E88E5", "Berlangsung": "#2E9E5B", "Selesai": "#8D8D8D"}
BUTTONS = {  # kind: (background, foreground, hover)
    "primary": (RED, WHITE, DARK_RED), "light": (WHITE, RED, PINK),
    "soft": ("#ECE7E2", DARK, "#DDD6CF"), "danger": (WHITE, RED, PINK),
}
BULAN = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def font(size=10, bold=False):
    """Tuple font standar aplikasi."""
    return ("Segoe UI", size, "bold" if bold else "normal")


def label(parent, text="", size=10, bold=False, fg=DARK, bg=BG, **kw):
    """Label teks dengan font tema; **kw diteruskan ke tk.Label."""
    return tk.Label(parent, text=text, fg=fg, bg=bg, font=font(size, bold), **kw)


def button(parent, text, command, kind="primary", **kw):
    """Tombol flat dengan efek hover."""
    bg, fg, hover = BUTTONS[kind]
    bg, fg = kw.pop("bg", bg), kw.pop("fg", fg)
    cfg = dict(bg=bg, fg=fg, relief="flat", bd=0, padx=16, pady=7, cursor="hand2",
               font=font(10, True), activebackground=hover, activeforeground=fg)
    if kind == "danger":
        cfg.update(highlightthickness=1, highlightbackground=RED)
    btn = tk.Button(parent, text=text, command=command, **(cfg | kw))
    btn.bind("<Enter>", lambda e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def entry(parent, **kw):
    """Kolom input satu baris bergaya tema."""
    return tk.Entry(parent, relief="flat", bg=WHITE, fg=DARK, font=font(10), highlightthickness=1,
                    highlightbackground=LINE, highlightcolor=RED, insertbackground=DARK, **kw)


def badge(parent, status):
    """Label kecil berwarna sesuai status event."""
    return tk.Label(parent, text=status, bg=STATUS_COLOR.get(status, MUTED), fg=WHITE,
                    font=font(8, True), padx=8, pady=1)


def tanggal_id(text):
    """'2026-12-25' -> '25 Des 2026'."""
    try:
        d = datetime.strptime(text, "%Y-%m-%d")
        return f"{d.day} {BULAN[d.month]} {d.year}"
    except (TypeError, ValueError):
        return text or "-"


def is_image(path):
    """True jika file dapat dibuka sebagai gambar yang valid."""
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        return False


def load_image(path, size, fit=False):
    """PhotoImage dari file gambar (fit=True memotong agar pas ukuran), atau None."""
    try:
        if path and Path(path).exists():
            with Image.open(path) as src:
                img = src.convert("RGBA")
            if fit:
                img = ImageOps.fit(img, size)
            else:
                img.thumbnail(size)
            return ImageTk.PhotoImage(img)
    except Exception:
        pass
    return None


def poster_view(parent, path, size, fit=False):
    """Widget gambar poster; jika belum ada gambar tampil placeholder bergaya Jepang."""
    img = load_image(path, size, fit)
    if img:
        widget = tk.Label(parent, image=img, bg=WHITE)
        widget.image = img
        return widget
    box = tk.Frame(parent, width=size[0], height=size[1], bg=PINK)
    box.pack_propagate(False)
    tk.Label(box, text="祭", fg=RED, bg=PINK, font=font(max(size[1] // 3, 12), True)).pack(expand=True)
    return box