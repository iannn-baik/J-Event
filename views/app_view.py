
"""Tampilan utama aplikasi J-Event (Tkinter)."""
import calendar, csv, shutil, uuid                 # kalender, ekspor CSV, salin gambar, nama file unik
import tkinter as tk                               # GUI bawaan Python
from datetime import date, timedelta               # tanggal hari ini & data contoh
from pathlib import Path
from tkinter import ttk, filedialog, messagebox    # ttk: Treeview/Combobox; dialog file & pesan

from components.event_card import EventCard
from components.navbar import Navbar
from components.theme import (RED, DARK_RED, PINK, BG, WHITE, DARK, MUTED, LINE, STATUS_COLOR,
                              font, label, button, entry, badge, tanggal_id, is_image, poster_view)
from models.admin import Admin
from modules.event_manager import EventManager
from modules.sorting import merge_sort
from modules.storage import Storage

IMG_DIR = Path("assets/images")
MAX_IMAGES = 5
SAMPLES = [  # (nama, kategori, selisih hari dari hari ini, waktu, lokasi, status, deskripsi)
    ("Lampung Matsuri", "Festival Jepang", 9, "16:00", "Taman Budaya Lampung", "Mendatang",
     "Festival musim panas ala Jepang: yukata, jajanan, dan pertunjukan taiko."),
    ("Cosplay Day Bandar Lampung", "Cosplay", -1, "10:00", "Mall Boemi Kedaton", "Berlangsung",
     "Kompetisi dan parade cosplay terbesar tahun ini."),
    ("Anime Gathering Akhir Tahun", "Anime Gathering", 21, "13:00", "Aula Universitas Lampung", "Mendatang",
     "Nonton bareng, kuis anime, dan bursa merchandise."),
    ("Lomba Origami Pelajar", "Kompetisi", 45, "09:00", "Perpustakaan Daerah Lampung", "Mendatang",
     "Lomba melipat origami untuk pelajar SMP dan SMA."),
    ("Workshop Kaligrafi Shodo", "Budaya Jepang", -30, "14:00", "Galeri Seni Lampung", "Selesai",
     "Belajar dasar kaligrafi Jepang bersama pengajar bersertifikat."),
]
STATUS = ["Mendatang", "Berlangsung", "Selesai"]
NAMA_BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]
# (kunci, label, baris, kolom, lebar kolom)
FORM_LAYOUT = [("nama", "Nama Event", 0, 0, 2), ("kategori", "Kategori", 1, 0, 1),
               ("status", "Status", 1, 1, 1), ("tanggal", "Tanggal (YYYY-MM-DD)", 2, 0, 1),
               ("waktu", "Waktu", 2, 1, 1), ("lokasi", "Lokasi", 3, 0, 2),
               ("deskripsi", "Deskripsi", 4, 0, 2)]


def remove_poster(path):
    """Hapus file poster lama dari assets/images agar tidak menumpuk."""
    p = Path(path) if path else None
    if p and p.exists() and p.resolve().parent == IMG_DIR.resolve():
        p.unlink()


class JEventApp:
    """Kelas antarmuka utama: menyusun halaman Beranda, Jelajahi, Kalender, dan Admin."""

    def __init__(self, root):
        """Siapkan jendela, gaya, navigasi, lalu tampilkan Beranda."""
        self.root, self.manager, self.admin, self.logged_in = root, EventManager(), Admin(), False
        self.categories = Storage.read_json("data/kategori.json", [])  # with open() + try/except di Storage
        root.title("J-Event")
        root.geometry("1180x760")
        root.minsize(980, 620)
        root.configure(bg=BG)
        self.setup_style()
        self.nav = Navbar(root, self.show)
        self.nav.pack(side="left", fill="y")
        tk.Frame(root, bg=LINE, width=1).pack(side="left", fill="y")
        self.body = tk.Frame(root, bg=BG)
        self.body.pack(side="left", fill="both", expand=True, padx=36, pady=24)
        self.show("home")

    def setup_style(self):
        """Atur gaya ttk (Treeview, Scrollbar, Combobox) sesuai tema."""
        s = ttk.Style(self.root)
        s.theme_use("clam")
        s.configure("Treeview", rowheight=34, font=font(10), background=WHITE,
                    fieldbackground=WHITE, foreground=DARK, borderwidth=0)
        s.configure("Treeview.Heading", font=font(10, True), background=PINK,
                    foreground=RED, relief="flat", padding=8)
        s.map("Treeview", background=[("selected", RED)], foreground=[("selected", WHITE)])
        s.map("Treeview.Heading", background=[("active", PINK)])
        s.configure("Vertical.TScrollbar", troughcolor=BG, background=LINE, borderwidth=0, arrowsize=14)
        s.configure("TCombobox", padding=5)

    # ---------- util ----------
    def clear(self):
        """Kosongkan area konten."""
        for w in self.body.winfo_children():
            w.destroy()

    def show(self, page):
        """Pindah halaman: bersihkan konten lalu panggil `<page>_page`."""
        self.clear()
        self.nav.set_active(page)
        getattr(self, f"{page}_page")()

    def header(self, title, sub=""):
        """Judul halaman; mengembalikan frame agar tombol bisa ditambahkan di kanan."""
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(fill="x", pady=(0, 16))
        box = tk.Frame(bar, bg=BG)
        box.pack(side="left")
        label(box, title, 22, True).pack(anchor="w")
        if sub:
            label(box, sub, fg=MUTED).pack(anchor="w")
        return bar

    def card_list(self, parent, rows, empty="Belum ada event."):
        """Kartu event dua kolom yang bisa di-scroll."""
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
        inner.columnconfigure((0, 1), weight=1, uniform="card")
        for i, row in enumerate(rows):
            EventCard(inner, row, self.detail).grid(row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=6)
        if not rows:
            label(inner, f"🎌\n{empty}", 12, fg=MUTED, justify="center").grid(row=0, column=0, columnspan=2, pady=50)

    def detail(self, event):
        """Jendela detail event lengkap dengan galeri gambar."""
        win = tk.Toplevel(self.root, bg=WHITE)
        win.title(event["nama"])
        win.resizable(False, False)
        images = ([event["poster"]] if event.get("poster") else []) + list(event.get("galeri", []))
        holder = tk.Frame(win, bg=WHITE)
        holder.pack(padx=30, pady=(30, 8))
        nav = tk.Frame(win, bg=WHITE)
        idx = [0]

        def show_image(step=0):
            """Tampilkan gambar berikutnya/sebelumnya pada galeri."""
            if images:
                idx[0] = (idx[0] + step) % len(images)
            for w in holder.winfo_children():
                w.destroy()
            poster_view(holder, images[idx[0]] if images else "", (480, 290), fit=True).pack()
            counter.config(text=f"{idx[0] + 1} / {len(images)}")

        button(nav, "‹", lambda: show_image(-1), "soft", pady=2).pack(side="left")
        counter = label(nav, "", 9, fg=MUTED, bg=WHITE)
        counter.pack(side="left", padx=14)
        button(nav, "›", lambda: show_image(1), "soft", pady=2).pack(side="left")
        if len(images) > 1:
            nav.pack(pady=(0, 6))
        show_image()

        badge(win, event["status"]).pack(anchor="w", padx=30)
        label(win, event["nama"], 17, True, RED, WHITE, wraplength=480, justify="left").pack(anchor="w", padx=30, pady=(8, 4))
        when = tanggal_id(event["tanggal"]) + (f' • {event["waktu"]}' if event.get("waktu") else "")
        for text in (f"📅  {when}", f'📍  {event["lokasi"]}', f'🏷  {event["kategori"]}'):
            label(win, text, 10, fg=MUTED, bg=WHITE).pack(anchor="w", padx=30)
        label(win, event.get("deskripsi") or "Belum ada deskripsi.", 10, bg=WHITE, wraplength=480,
              justify="left").pack(anchor="w", padx=30, pady=(14, 0))
        button(win, "Tutup", win.destroy, "soft").pack(pady=20)

    # ---------- halaman ----------
    def home_page(self):
        """Beranda: banner, statistik, dan event terdekat."""
        hero = tk.Frame(self.body, bg=RED)
        hero.pack(fill="x")
        text = tk.Frame(hero, bg=RED)
        text.pack(side="left", padx=32, pady=26)
        label(text, "J-EVENT • LAMPUNG", 9, True, "#FFCDD2", RED).pack(anchor="w")
        label(text, "Temukan festival, cosplay\ndan budaya Jepang", 22, True, WHITE, RED,
              justify="left").pack(anchor="w", pady=(4, 14))
        button(text, "Jelajahi Event  →", lambda: self.show("explore"), "light").pack(anchor="w")
        logo = tk.Canvas(hero, width=150, height=150, bg=RED, highlightthickness=0)
        logo.create_oval(15, 15, 135, 135, fill=WHITE, outline="")
        logo.create_text(75, 75, text="祭", fill=RED, font=font(48, True))
        logo.pack(side="right", padx=32)

        stats = self.manager.statistics()
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="x", pady=16)
        items = [("Total Event", "total", RED), ("Mendatang", "mendatang", STATUS_COLOR["Mendatang"]),
                 ("Berlangsung", "berlangsung", STATUS_COLOR["Berlangsung"]), ("Selesai", "selesai", STATUS_COLOR["Selesai"])]
        for i, (name, key, color) in enumerate(items):
            row.columnconfigure(i, weight=1, uniform="stat")
            box = tk.Frame(row, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
            box.grid(row=0, column=i, sticky="ew", padx=6)
            tk.Frame(box, bg=color, width=5).pack(side="left", fill="y")
            inner = tk.Frame(box, bg=WHITE, padx=16, pady=12)
            inner.pack(side="left")
            label(inner, str(stats[key]), 22, True, color, WHITE).pack(anchor="w")
            label(inner, name, 9, fg=MUTED, bg=WHITE).pack(anchor="w")

        label(self.body, "Event terdekat", 14, True).pack(anchor="w", pady=(0, 4))
        frame = tk.Frame(self.body, bg=BG)
        frame.pack(fill="both", expand=True)
        soon = merge_sort(self.manager.get_all("Mendatang", "Berlangsung"), "tanggal")[:6]
        self.card_list(frame, soon, "Belum ada event mendatang.")

    def explore_page(self):
        """Jelajahi: pencarian kata kunci, filter kategori/status, dan pengurutan."""
        self.header("Jelajahi Event", "Cari event Jepang yang sedang dan akan berlangsung")
        bar = tk.Frame(self.body, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=14, pady=10)
        bar.pack(fill="x")
        keyword, status = tk.StringVar(), tk.StringVar(value="Semua")
        label(bar, "🔎", 11, bg=WHITE).pack(side="left")
        tk.Entry(bar, textvariable=keyword, relief="flat", font=font(11), width=34).pack(side="left", padx=8, ipady=3)
        category = ttk.Combobox(bar, values=["Semua kategori"] + self.categories, state="readonly", width=18)
        category.set("Semua kategori")
        order = ttk.Combobox(bar, values=["tanggal", "nama"], state="readonly", width=9)
        order.set("tanggal")
        descending = [False]
        direction = button(bar, "↑", lambda: toggle_direction(), "soft", padx=8, pady=1)
        direction.pack(side="right", padx=(6, 0))
        order.pack(side="right")
        label(bar, "Urutkan:", 9, fg=MUTED, bg=WHITE).pack(side="right", padx=8)
        category.pack(side="right", padx=10)
        chips = tk.Frame(self.body, bg=BG)
        chips.pack(fill="x", pady=(10, 0))
        count = label(self.body, "", 9, fg=MUTED)
        count.pack(anchor="w", pady=(8, 2))
        result = tk.Frame(self.body, bg=BG)
        result.pack(fill="both", expand=True)

        def refresh(*_):
            """Terapkan pencarian, filter, dan urutan lalu gambar ulang hasil."""
            for w in result.winfo_children():
                w.destroy()
            rows = self.manager.search(keyword.get())
            if category.get() != "Semua kategori":
                rows = [r for r in rows if r["kategori"] == category.get()]
            if status.get() != "Semua":
                rows = [r for r in rows if r["status"] == status.get()]
            count.config(text=f"{len(rows)} event ditemukan")
            self.card_list(result, merge_sort(rows, order.get(), descending[0]), "Tidak ada event yang cocok.")

        def toggle_direction():
            """Balik arah urutan naik/turun."""
            descending[0] = not descending[0]
            direction.config(text="↓" if descending[0] else "↑")
            refresh()

        def draw_chips():
            """Gambar tombol filter status."""
            for w in chips.winfo_children():
                w.destroy()
            for name in ["Semua"] + STATUS:
                button(chips, name, lambda n=name: pick(n), "primary" if status.get() == name else "soft",
                       padx=14, pady=4).pack(side="left", padx=(0, 6))

        def pick(name):
            """Pilih filter status."""
            status.set(name)
            self.root.after_idle(lambda: (draw_chips(), refresh()))  # tunda: tombol menghancurkan dirinya sendiri

        keyword.trace_add("write", refresh)
        for box in (category, order):
            box.bind("<<ComboboxSelected>>", refresh)
        draw_chips()
        refresh()

    def calendar_page(self, year=None, month=None):
        """Kalender bulanan; tanggal yang memiliki event berwarna merah."""
        today = date.today()
        year, month = year or today.year, month or today.month
        prev_ym = (year - 1, 12) if month == 1 else (year, month - 1)
        next_ym = (year + 1, 1) if month == 12 else (year, month + 1)
        bar = self.header(f"{NAMA_BULAN[month]} {year}", "Klik tanggal berwarna merah untuk melihat event")
        for text, ym in (("›", next_ym), ("Hari ini", (today.year, today.month)), ("‹", prev_ym)):
            button(bar, text, lambda ym=ym: self.show_calendar(*ym), "soft").pack(side="right", padx=3)

        by_date = {}
        for row in self.manager.records:
            by_date.setdefault(row["tanggal"], []).append(row)
        grid = tk.Frame(self.body, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=12, pady=12)
        grid.pack(fill="x")
        for c, name in enumerate(["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]):
            grid.columnconfigure(c, weight=1, uniform="day")
            label(grid, name, 9, True, RED if c == 6 else MUTED, WHITE).grid(row=0, column=c, pady=(0, 6))
        day_box = tk.Frame(self.body, bg=BG)
        day_box.pack(fill="both", expand=True, pady=(12, 0))

        def pick(key, rows):
            """Tampilkan event pada tanggal yang diklik."""
            for w in day_box.winfo_children():
                w.destroy()
            label(day_box, f"Event pada {tanggal_id(key)}", 12, True).pack(anchor="w")
            body = tk.Frame(day_box, bg=BG)
            body.pack(fill="both", expand=True)
            self.card_list(body, rows, "Tidak ada event pada tanggal ini.")

        for r, week in enumerate(calendar.monthcalendar(year, month), start=1):
            for c, day in enumerate(week):
                if not day:
                    continue
                key = f"{year}-{month:02d}-{day:02d}"
                rows = by_date.get(key, [])
                dots = "●" * min(len(rows), 3)
                kw = dict(width=6, pady=4, font=font(10, bool(rows)))
                if key == today.isoformat():
                    kw.update(highlightthickness=2, highlightbackground=DARK)
                if not rows:
                    kw["fg"] = RED if c == 6 else DARK
                button(grid, f"{day}\n{dots or ' '}", lambda k=key, rs=rows: pick(k, rs),
                       "primary" if rows else "light", **kw).grid(row=r, column=c, sticky="ew", padx=3, pady=3)

    def show_calendar(self, year, month):
        """Render ulang kalender untuk bulan tertentu."""
        self.clear()
        self.calendar_page(year, month)

    def admin_page(self):
        """Admin: tabel data (cari, urut per kolom), tambah/ubah/hapus, ekspor CSV."""
        if not self.logged_in:
            return self.login_view()
        bar = self.header("Kelola Event", f"{len(self.manager.records)} event tersimpan")
        button(bar, "Logout", self.logout, "soft").pack(side="right")
        button(bar, "Hapus", self.delete_selected, "danger").pack(side="right", padx=8)
        button(bar, "Edit", self.edit_selected, "soft").pack(side="right")
        button(bar, "+ Tambah Event", self.event_form).pack(side="right", padx=8)

        query = tk.StringVar()
        tools = tk.Frame(self.body, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=12, pady=8)
        tools.pack(fill="x", pady=(0, 10))
        label(tools, "🔎", 11, bg=WHITE).pack(side="left")
        tk.Entry(tools, textvariable=query, relief="flat", font=font(11), width=40).pack(side="left", padx=8, ipady=2)
        button(tools, "Ekspor CSV", self.export_csv, "soft", pady=4).pack(side="right")
        if not self.manager.records:
            button(tools, "Isi Data Contoh", self.load_samples, "soft", pady=4).pack(side="right", padx=8)

        cols = {"id": ("ID", 45), "nama": ("Nama Event", 250), "kategori": ("Kategori", 130),
                "tanggal": ("Tanggal", 100), "lokasi": ("Lokasi", 160), "status": ("Status", 100), "gambar": ("Gambar", 70)}
        wrap = tk.Frame(self.body, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
        wrap.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(wrap, columns=list(cols), show="headings", selectmode="browse")
        sort = {"key": "tanggal", "reverse": False}  # status pengurutan kolom saat ini
        for col, (title, width) in cols.items():
            self.tree.heading(col, text=title, command=(lambda c=col: sort_by(c)) if col != "gambar" else "")
            self.tree.column(col, width=width, anchor="center" if col in ("id", "gambar") else "w")
        scroll = ttk.Scrollbar(wrap, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

        def fill(*_):
            """Isi ulang tabel sesuai kata kunci dan urutan kolom."""
            for item in self.tree.get_children():
                self.tree.delete(item)
            for col, (title, _) in cols.items():  # penanda arah urutan pada judul kolom
                arrow = (" ▼" if sort["reverse"] else " ▲") if col == sort["key"] else ""
                self.tree.heading(col, text=title + arrow)
            for row in merge_sort(self.manager.search(query.get()), sort["key"], sort["reverse"]):
                total = len(row.get("galeri", [])) + (1 if row.get("poster") else 0)
                self.tree.insert("", "end", values=[row[c] for c in list(cols)[:-1]] + [f"🖼 {total}" if total else "-"])

        def sort_by(col):
            """Klik judul kolom: urutkan naik; klik lagi untuk membalik arah."""
            sort["reverse"] = not sort["reverse"] if sort["key"] == col else False
            sort["key"] = col
            fill()

        query.trace_add("write", fill)
        fill()

    def export_csv(self):
        """Ekspor seluruh data event ke file CSV (with open mode 'w')."""
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="event-j-event.csv",
                                            filetypes=[("File CSV", "*.csv")])
        if not path:
            return
        fields = ["id", "nama", "kategori", "tanggal", "waktu", "lokasi", "status", "deskripsi"]
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig agar rapi di Excel
                writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
                writer.writeheader()
                writer.writerows(self.manager.records)
        except OSError as error:
            return messagebox.showerror("Gagal ekspor", str(error))
        messagebox.showinfo("Berhasil", f"{len(self.manager.records)} event diekspor ke:\n{path}")

    def load_samples(self):
        """Isi data contoh agar aplikasi tidak kosong saat pertama dijalankan."""
        for nama, kategori, offset, waktu, lokasi, status, deskripsi in SAMPLES:
            self.manager.add(nama=nama, kategori=kategori, waktu=waktu, lokasi=lokasi, status=status,
                             deskripsi=deskripsi, tanggal=(date.today() + timedelta(days=offset)).isoformat())
        self.show("admin")

    def login_view(self):
        """Form login admin."""
        box = tk.Frame(self.body, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=44, pady=32)
        box.place(relx=0.5, rely=0.42, anchor="center")
        logo = tk.Canvas(box, width=70, height=70, bg=WHITE, highlightthickness=0)
        logo.create_oval(2, 2, 68, 68, fill=RED, outline="")
        logo.create_text(35, 35, text="祭", fill=WHITE, font=font(26, True))
        logo.pack()
        label(box, "Login Admin", 18, True, RED, WHITE).pack(pady=(8, 2))
        label(box, "Masuk untuk mengelola event", 9, fg=MUTED, bg=WHITE).pack(pady=(0, 16))
        user, pwd = entry(box, width=30), entry(box, width=30, show="•")
        for text, field in (("Username", user), ("Password", pwd)):
            label(box, text, 9, True, MUTED, WHITE).pack(anchor="w")
            field.pack(pady=(2, 12), ipady=5)

        def login(_=None):
            """Verifikasi kredensial lalu buka halaman admin."""
            if self.admin.authenticate(user.get(), pwd.get()):
                self.logged_in = True
                self.show("admin")
            else:
                messagebox.showerror("Login gagal", "Username atau password salah.")

        pwd.bind("<Return>", login)
        button(box, "Masuk", login).pack(fill="x", pady=(4, 0))

    def logout(self):
        """Keluar dari mode admin."""
        self.logged_in = False
        self.show("admin")

    def selected(self):
        """Event yang dipilih pada tabel admin, atau None jika belum memilih."""
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Pilih event", "Pilih event pada tabel terlebih dahulu.")
            return None
        event_id = int(self.tree.item(sel[0])["values"][0])
        return next(r for r in self.manager.records if int(r["id"]) == event_id)

    def edit_selected(self):
        """Buka form ubah untuk event terpilih."""
        if row := self.selected():
            self.event_form(row)

    def delete_selected(self):
        """Hapus event terpilih beserta file gambarnya setelah konfirmasi."""
        if (row := self.selected()) and messagebox.askyesno("Hapus", f'Hapus "{row["nama"]}"?'):
            self.manager.delete(row["id"])
            for path in [row.get("poster")] + row.get("galeri", []):
                remove_poster(path)
            self.show("admin")

    # ---------- form tambah/edit + upload gambar ----------
    def event_form(self, old=None):
        """Form tambah/ubah event, termasuk pengelolaan galeri gambar."""
        old = old or {}
        win = tk.Toplevel(self.root, bg=WHITE)
        win.title("Form Event")
        win.geometry("580x730")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        head = tk.Frame(win, bg=RED)
        head.pack(fill="x")
        label(head, "Edit Event" if old else "Tambah Event Baru", 16, True, WHITE, RED).pack(anchor="w", padx=28, pady=16)
        form = tk.Frame(win, bg=WHITE, padx=23, pady=10)
        form.pack(fill="both", expand=True)
        form.columnconfigure((0, 1), weight=1, uniform="f")

        cats = self.categories + ([old["kategori"]] if old.get("kategori") not in self.categories + [None] else [])
        choices = {"kategori": cats, "status": STATUS}
        defaults = {} if old else {"status": "Mendatang", "tanggal": date.today().isoformat()}
        widgets = {}
        for key, text, r, c, span in FORM_LAYOUT:
            cell = tk.Frame(form, bg=WHITE)
            cell.grid(row=r, column=c, columnspan=span, sticky="ew", padx=5, pady=4)
            label(cell, text, 9, True, MUTED, WHITE).pack(anchor="w", pady=(0, 2))
            val = old.get(key) or defaults.get(key, "")
            if key == "deskripsi":
                w = tk.Text(cell, height=4, wrap="word", relief="flat", font=font(10), highlightthickness=1,
                            highlightbackground=LINE, highlightcolor=RED)
                w.insert("1.0", val)
            elif key in choices:
                w = ttk.Combobox(cell, values=choices[key], state="readonly")
                w.set(val)
            else:
                w = entry(cell)
                w.insert(0, val)
            w.pack(fill="x", ipady=4 if isinstance(w, tk.Entry) else 0)
            widgets[key] = w

        # Galeri gambar: gambar pertama = cover
        images = ([old["poster"]] if old.get("poster") else []) + list(old.get("galeri", []))
        cell = tk.Frame(form, bg=WHITE)
        cell.grid(row=5, column=0, columnspan=2, sticky="ew", padx=5, pady=(10, 4))
        label(cell, f"Gambar Event (maks. {MAX_IMAGES}, gambar pertama jadi cover)", 9, True, MUTED, WHITE).pack(anchor="w", pady=(0, 4))
        strip = tk.Frame(cell, bg=WHITE)
        strip.pack(anchor="w")

        def mini(parent, text, command, fg):
            """Tombol teks kecil untuk thumbnail."""
            return tk.Button(parent, text=text, command=command, relief="flat", bd=0, bg=WHITE, fg=fg,
                             font=font(9, True), cursor="hand2", padx=2)

        def refresh():
            """Gambar ulang daftar thumbnail gambar."""
            for w in strip.winfo_children():
                w.destroy()
            if not images:
                poster_view(strip, "", (84, 62)).pack(side="left")
            for i, path in enumerate(images):
                item = tk.Frame(strip, bg=WHITE)
                item.pack(side="left", padx=(0, 8))
                poster_view(item, path, (84, 62), fit=True).pack()
                row = tk.Frame(item, bg=WHITE)
                row.pack(fill="x")
                label(row, "Cover" if i == 0 else f"#{i + 1}", 8, True, RED if i == 0 else MUTED, WHITE).pack(side="left")
                mini(row, "✕", lambda i=i: drop(i), RED).pack(side="right")
                if i:
                    mini(row, "★", lambda i=i: set_cover(i), "#E0A100").pack(side="right")

        def add():
            """Tambah gambar baru (maks. MAX_IMAGES)."""
            picked = [p for p in filedialog.askopenfilenames(parent=win, title="Pilih Gambar Event", filetypes=[
                ("File Gambar", "*.png *.jpg *.jpeg *.gif *.webp")]) if p not in images]
            room = MAX_IMAGES - len(images)
            images.extend(picked[:room])
            if len(picked) > room:
                messagebox.showinfo("Batas gambar", f"Maksimal {MAX_IMAGES} gambar per event.", parent=win)
            refresh()

        def drop(i):
            """Buang gambar ke-i."""
            images.pop(i)
            refresh()

        def set_cover(i):
            """Jadikan gambar ke-i sebagai cover."""
            images.insert(0, images.pop(i))
            refresh()

        button(cell, "+ Tambah Gambar", add, pady=5).pack(anchor="w", pady=(8, 0))
        refresh()

        def save():
            """Validasi, salin gambar baru ke assets/images, lalu simpan event."""
            data = {k: (w.get("1.0", "end") if isinstance(w, tk.Text) else w.get()).strip()
                    for k, w in widgets.items()}
            copied, final = [], []
            try:
                for path in images:
                    src = Path(path)
                    if src.exists() and src.resolve().parent != IMG_DIR.resolve():
                        if not is_image(src):
                            raise ValueError(f"{src.name} bukan gambar yang valid.")
                        IMG_DIR.mkdir(parents=True, exist_ok=True)  # salin gambar baru ke assets/images
                        dest = IMG_DIR / f"img_{uuid.uuid4().hex}{src.suffix.lower()}"
                        shutil.copy2(src, dest)
                        copied.append(dest)
                        path = dest.as_posix()
                    final.append(path)
                data["poster"], data["galeri"] = (final[0] if final else ""), final[1:]
                if old:
                    self.manager.update(old["id"], **data)
                else:
                    self.manager.add(**data)
            except (ValueError, OSError) as error:
                for f in copied:
                    f.unlink(missing_ok=True)
                return messagebox.showerror("Gagal menyimpan", str(error), parent=win)
            for path in [old.get("poster")] + old.get("galeri", []):  # buang file yang tidak dipakai lagi
                if path not in final:
                    remove_poster(path)
            win.destroy()
            self.show("admin")

        foot = tk.Frame(win, bg=WHITE)
        foot.pack(fill="x", padx=28, pady=(0, 18))
        button(foot, "Simpan Event", save, padx=24).pack(side="right")
        button(foot, "Batal", win.destroy, "soft").pack(side="right", padx=8)