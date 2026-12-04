"""Tampilan utama aplikasi J-Event (Tkinter)."""
import calendar, json, shutil, uuid
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

from components.navbar import Navbar
from components.event_card import EventCard, load_image
from models.admin import Admin
from modules.event_manager import EventManager
from modules.sorting import selection_sort

RED, WHITE, DARK, MUTED, BG = "#C62828", "#FFFFFF", "#292929", "#777777", "#F7F7F7"
IMG_DIR = Path("assets/images")
STATUS = ["Mendatang", "Berlangsung", "Selesai"]
FIELDS = [("Nama Event", "nama"), ("Kategori", "kategori"), ("Tanggal YYYY-MM-DD", "tanggal"),
          ("Waktu", "waktu"), ("Lokasi", "lokasi"), ("Deskripsi", "deskripsi"), ("Status", "status")]
BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


def label(parent, text, size=10, bold=False, fg=DARK, bg=BG, **kw):
    return tk.Label(parent, text=text, fg=fg, bg=bg,
                    font=("Segoe UI", size, "bold" if bold else "normal"), **kw)


def button(parent, text, command, bg=RED, fg=WHITE, **kw):
    opts = dict(relief="flat", padx=14, pady=6, cursor="hand2") | kw
    return tk.Button(parent, text=text, command=command, bg=bg, fg=fg, **opts)


class JEventApp:
    def __init__(self, root):
        self.root, self.manager, self.admin, self.logged_in = root, EventManager(), Admin(), False
        try:
            self.categories = json.loads(Path("data/kategori.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.categories = []
        root.title("J-Event")
        root.geometry("1100x700")
        root.configure(bg=BG)
        Navbar(root, self.show).pack(side="left", fill="y")
        self.body = tk.Frame(root, bg=BG)
        self.body.pack(side="left", fill="both", expand=True, padx=30, pady=20)
        self.show("home")

    # ---------- util ----------
    def show(self, page):
        for w in self.body.winfo_children():
            w.destroy()
        getattr(self, f"{page}_page")()

    def card_list(self, parent, rows):
        """Daftar kartu event yang bisa di-scroll."""
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        bar = ttk.Scrollbar(parent, command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=bar.set)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind("<Enter>", lambda e: canvas.bind_all(
            "<MouseWheel>", lambda ev: canvas.yview_scroll(-ev.delta // 120, "units")))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        bar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        for row in rows:
            EventCard(inner, row, self.detail).pack(fill="x", pady=5)
        if not rows:
            label(inner, "Belum ada event.", fg=MUTED).pack(pady=30)

    def detail(self, event):
        win = tk.Toplevel(self.root, bg=WHITE)
        win.title(event["nama"])
        win.geometry("520x620")
        win.img = load_image(event.get("poster"), (460, 320))
        if win.img:
            tk.Label(win, image=win.img, bg=WHITE).pack(pady=15)
        label(win, event["nama"], 16, True, RED, WHITE, wraplength=460).pack()
        info = f'{event["tanggal"]} {event.get("waktu", "")} • {event["lokasi"]}\n{event["kategori"]} • {event["status"]}'
        label(win, info, 10, fg=MUTED, bg=WHITE).pack(pady=8)
        label(win, event.get("deskripsi") or "Tidak ada deskripsi.", bg=WHITE,
              wraplength=460, justify="left").pack(padx=30)

    # ---------- halaman ----------
    def home_page(self):
        label(self.body, "Selamat datang di J-Event", 22, True, RED).pack(anchor="w")
        label(self.body, "Event Jepang di Lampung", fg=MUTED).pack(anchor="w", pady=(0, 15))
        stats = self.manager.statistics()
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="x", pady=(0, 15))
        for name, key in [("Total", "total"), ("Mendatang", "mendatang"),
                          ("Berlangsung", "berlangsung"), ("Selesai", "selesai")]:
            box = tk.Frame(row, bg=WHITE, padx=25, pady=12)
            box.pack(side="left", padx=(0, 10))
            label(box, str(stats[key]), 22, True, RED, WHITE).pack()
            label(box, name, 9, fg=MUTED, bg=WHITE).pack()
        label(self.body, "Event terdekat", 13, True).pack(anchor="w", pady=(0, 5))
        soon = selection_sort(self.manager.get_all("Mendatang", "Berlangsung"), "tanggal")[:5]
        frame = tk.Frame(self.body, bg=BG)
        frame.pack(fill="both", expand=True)
        self.card_list(frame, soon)

    def explore_page(self):
        label(self.body, "Jelajahi Event", 20, True, RED).pack(anchor="w", pady=(0, 10))
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(fill="x", pady=(0, 10))
        keyword = tk.StringVar()
        category = ttk.Combobox(bar, values=["Semua"] + self.categories, state="readonly", width=18)
        category.set("Semua")
        order = ttk.Combobox(bar, values=["tanggal", "nama"], state="readonly", width=10)
        order.set("tanggal")
        tk.Entry(bar, textvariable=keyword, width=30).pack(side="left", padx=(0, 10), ipady=3)
        category.pack(side="left", padx=(0, 10))
        label(bar, "Urut:").pack(side="left")
        order.pack(side="left", padx=5)
        result = tk.Frame(self.body, bg=BG)
        result.pack(fill="both", expand=True)

        def refresh(*_):
            for w in result.winfo_children():
                w.destroy()
            rows = self.manager.search(keyword.get())
            if category.get() != "Semua":
                rows = [r for r in rows if r["kategori"] == category.get()]
            self.card_list(result, selection_sort(rows, order.get()))

        keyword.trace_add("write", refresh)
        for box in (category, order):
            box.bind("<<ComboboxSelected>>", refresh)
        refresh()

    def calendar_page(self, year=None, month=None):
        today = date.today()
        year, month = year or today.year, month or today.month
        prev_y, prev_m = (year - 1, 12) if month == 1 else (year, month - 1)
        next_y, next_m = (year + 1, 1) if month == 12 else (year, month + 1)
        head = tk.Frame(self.body, bg=BG)
        head.pack(fill="x")
        button(head, "◀", lambda: self.show_calendar(prev_y, prev_m)).pack(side="left")
        label(head, f"{BULAN[month]} {year}", 18, True, RED).pack(side="left", padx=20)
        button(head, "▶", lambda: self.show_calendar(next_y, next_m)).pack(side="left")

        by_date = {}
        for row in self.manager.records:
            by_date.setdefault(row["tanggal"], []).append(row)
        grid = tk.Frame(self.body, bg=BG)
        grid.pack(pady=15)
        for c, name in enumerate(["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]):
            label(grid, name, 9, True, MUTED).grid(row=0, column=c, padx=2)
        day_box = tk.Frame(self.body, bg=BG)
        day_box.pack(fill="both", expand=True)

        def pick(rows):
            for w in day_box.winfo_children():
                w.destroy()
            self.card_list(day_box, rows)

        for r, week in enumerate(calendar.monthcalendar(year, month), start=1):
            for c, day in enumerate(week):
                if not day:
                    continue
                rows = by_date.get(f"{year}-{month:02d}-{day:02d}", [])
                text = f"{day}\n{len(rows)} event" if rows else f"{day}\n"
                button(grid, text, lambda rows=rows: pick(rows), width=8,
                       bg=RED if rows else WHITE, fg=WHITE if rows else DARK).grid(row=r, column=c, padx=2, pady=2)

    def show_calendar(self, year, month):
        for w in self.body.winfo_children():
            w.destroy()
        self.calendar_page(year, month)

    def admin_page(self):
        if not self.logged_in:
            return self.login_view()
        head = tk.Frame(self.body, bg=BG)
        head.pack(fill="x", pady=(0, 10))
        label(head, "Kelola Event", 20, True, RED).pack(side="left")
        button(head, "Logout", self.logout, bg="#E9E9E9", fg=DARK).pack(side="right")
        for text, cmd in [("Hapus", self.delete_selected), ("Edit", lambda: self.edit_selected()),
                          ("+ Tambah", self.event_form)]:
            button(head, text, cmd).pack(side="right", padx=5)
        cols = ("id", "nama", "kategori", "tanggal", "lokasi", "status", "poster")
        self.tree = ttk.Treeview(self.body, columns=cols, show="headings")
        for col, width in zip(cols, (40, 220, 120, 100, 150, 100, 60)):
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=width)
        for row in selection_sort(self.manager.records, "tanggal"):
            self.tree.insert("", "end", values=[row[c] for c in cols[:-1]] + ["✔" if row.get("poster") else "-"])
        self.tree.pack(fill="both", expand=True)

    def login_view(self):
        box = tk.Frame(self.body, bg=WHITE, padx=40, pady=30)
        box.place(relx=0.5, rely=0.4, anchor="center")
        label(box, "Login Admin", 18, True, RED, WHITE).pack(pady=(0, 15))
        user, pwd = tk.Entry(box, width=28), tk.Entry(box, width=28, show="*")
        for text, entry in (("Username", user), ("Password", pwd)):
            label(box, text, bg=WHITE).pack(anchor="w")
            entry.pack(pady=(2, 10), ipady=3)

        def login(_=None):
            if self.admin.authenticate(user.get(), pwd.get()):
                self.logged_in = True
                self.show("admin")
            else:
                messagebox.showerror("Login gagal", "Username atau password salah.")

        pwd.bind("<Return>", login)
        button(box, "Masuk", login).pack(pady=5)

    def logout(self):
        self.logged_in = False
        self.show("admin")

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Pilih event", "Pilih event pada tabel terlebih dahulu.")
            return None
        event_id = int(self.tree.item(sel[0])["values"][0])
        return next(r for r in self.manager.records if int(r["id"]) == event_id)

    def edit_selected(self):
        if row := self.selected():
            self.event_form(row)

    def delete_selected(self):
        if (row := self.selected()) and messagebox.askyesno("Hapus", f'Hapus "{row["nama"]}"?'):
            self.manager.delete(row["id"])
            self.show("admin")

    # ---------- form tambah/edit + upload gambar ----------
    def event_form(self, old=None):
        old = old or {}
        win = tk.Toplevel(self.root, bg=WHITE)
        win.title("Form Event")
        win.geometry("500x820")
        win.transient(self.root)
        win.grab_set()
        label(win, "Form Data Event", 19, True, RED, WHITE).pack(pady=12)
        box = tk.Frame(win, bg=WHITE)
        box.pack(fill="both", expand=True, padx=30)

        choices = {"kategori": self.categories + ([old["kategori"]] if old.get("kategori") not in self.categories + [None] else []),
                   "status": STATUS}
        widgets = {}
        for text, key in FIELDS:
            label(box, text, bg=WHITE).pack(anchor="w", pady=(4, 1))
            if key == "deskripsi":
                w = tk.Text(box, height=4, width=48)
                w.insert("1.0", old.get(key, ""))
            elif key in choices:
                w = ttk.Combobox(box, values=choices[key], state="readonly")
                w.set(old.get(key) or ("Mendatang" if key == "status" else ""))
            else:
                w = tk.Entry(box, width=48)
                w.insert(0, old.get(key, ""))
            w.pack(fill="x")
            widgets[key] = w

        # Upload poster / gambar
        poster = tk.StringVar(value=old.get("poster", ""))
        label(box, "Poster Event", bg=WHITE).pack(anchor="w", pady=(8, 3))
        preview = tk.Label(box, bg="#F1F1F1", fg=MUTED)
        preview.pack(anchor="w")

        def refresh_preview():
            img = load_image(poster.get(), (200, 140))
            preview.config(image=img or "", text="" if img else "Belum ada poster",
                           width=0 if img else 25, height=0 if img else 7)
            preview.image = img

        def choose():
            path = filedialog.askopenfilename(title="Pilih Poster Event", filetypes=[
                ("File Gambar", "*.png *.jpg *.jpeg *.gif *.webp"), ("Semua File", "*.*")])
            if path:
                poster.set(path)
                refresh_preview()

        def clear():
            poster.set("")
            refresh_preview()

        row = tk.Frame(box, bg=WHITE)
        row.pack(anchor="w", pady=5)
        button(row, "Pilih Gambar", choose, bg="#E9E9E9", fg=DARK).pack(side="left")
        button(row, "Hapus Gambar", clear, bg="#E9E9E9", fg=DARK).pack(side="left", padx=8)
        refresh_preview()

        def save():
            data = {k: (w.get("1.0", "end") if isinstance(w, tk.Text) else w.get()).strip()
                    for k, w in widgets.items()}
            try:
                src = Path(poster.get()) if poster.get() else None
                if src and src.exists() and src.resolve().parent != IMG_DIR.resolve():
                    IMG_DIR.mkdir(parents=True, exist_ok=True)   # salin gambar baru ke assets/images
                    dest = IMG_DIR / f"poster_{uuid.uuid4().hex}{src.suffix.lower()}"
                    shutil.copy2(src, dest)
                    data["poster"] = dest.as_posix()
                else:
                    data["poster"] = poster.get()
                if old:
                    self.manager.update(old["id"], **data)
                else:
                    self.manager.add(**data)
            except (ValueError, OSError) as error:
                return messagebox.showerror("Gagal menyimpan", str(error), parent=win)
            win.destroy()
            self.show("admin")

        button(box, "Simpan Event", save, padx=25, pady=9).pack(pady=15)
