"""Operasi baca dan tulis data JSON menggunakan context manager."""
import json
from pathlib import Path

class Storage:
    def __init__(self, filename="data/events.json"):
        self.path = Path(filename)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump([], file, indent=4, ensure_ascii=False)

    def load(self):
        """Memuat data event. File hilang atau rusak ditangani tanpa crash."""
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Format data event harus berupa list.")
            return data
        except FileNotFoundError:
            return []
        except (json.JSONDecodeError, ValueError) as error:
            print(f"Gagal membaca data: {error}")
            return []

    def save(self, records):
        """Menyimpan seluruh data event secara permanen."""
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=4, ensure_ascii=False)
