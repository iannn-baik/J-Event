"""Modul penyimpanan: baca/tulis data JSON secara permanen memakai `with open()`."""
import json
from datetime import datetime
from pathlib import Path


class Storage:
    """Mengelola file data event (JSON) dan file log aktivitas (teks)."""

    def __init__(self, filename="data/events.json"):
        """Siapkan folder dan buat file data kosong bila belum ada (mode 'x')."""
        self.path = Path(filename)
        self.log_path = self.path.with_name("activity.log")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.path, "x", encoding="utf-8") as file:  # 'x' = buat file baru, gagal jika sudah ada
                json.dump([], file, indent=4, ensure_ascii=False)
        except FileExistsError:
            pass  # file sudah ada: tidak perlu dibuat ulang

    @staticmethod
    def read_json(path, default=None):
        """Membaca file JSON berisi list; mengembalikan `default` jika hilang/rusak (tanpa crash)."""
        try:
            with open(path, "r", encoding="utf-8") as file:  # 'r' = baca
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Format data harus berupa list.")
            return data
        except FileNotFoundError:
            return [] if default is None else default
        except (ValueError, OSError) as error:  # JSONDecodeError adalah turunan ValueError
            print(f"Gagal membaca {path}: {error}")
            return [] if default is None else default

    def load(self):
        """Memuat seluruh data event dari file."""
        return self.read_json(self.path)

    def save(self, records):
        """Menyimpan seluruh data event (menimpa isi lama, mode 'w')."""
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=4, ensure_ascii=False)

    def log(self, message):
        """Menambah satu baris riwayat aktivitas di akhir file (mode 'a'); kegagalan tidak fatal."""
        try:
            with open(self.log_path, "a", encoding="utf-8") as file:
                file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} | {message}\n")
        except OSError as error:
            print(f"Gagal menulis log: {error}")