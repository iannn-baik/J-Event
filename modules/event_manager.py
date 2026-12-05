"""Modul layanan (services): logika pengelolaan event yang terpisah dari antarmuka."""
from models.event import Event
from modules.analytics import count_by_status, filter_records
from modules.searching import search_events
from modules.sorting import merge_sort
from modules.storage import Storage
from modules.validation import validate_event


class EventManager:
    """Mengelola daftar event: tambah, ubah, hapus, cari, urutkan, dan statistik."""

    def __init__(self, storage=None):
        """Memuat data dari storage; baris yang rusak dilewati agar aplikasi tidak crash."""
        self.storage = storage or Storage()
        self.records = []
        for row in self.storage.load():
            try:
                self.records.append(Event.from_dict(dict(row)).to_dict())
            except (TypeError, ValueError):
                self.storage.log(f"Baris data rusak dilewati: {row!r}")

    def _next_id(self):
        """ID berikutnya = ID terbesar + 1."""
        return max((int(row.get("id", 0)) for row in self.records), default=0) + 1

    def add(self, **kwargs):
        """Validasi lalu simpan event baru; mengembalikan data event."""
        validate_event(kwargs)
        event = Event(id=self._next_id(), **kwargs)
        self.records.append(event.to_dict())
        self.storage.save(self.records)
        self.storage.log(f"TAMBAH #{event.id} {event.nama}")
        return event.to_dict()

    def update(self, event_id, **kwargs):
        """Validasi lalu ganti isi event dengan ID tertentu."""
        validate_event(kwargs)
        for index, row in enumerate(self.records):
            if int(row["id"]) == int(event_id):
                self.records[index] = Event(id=int(event_id), **kwargs).to_dict()
                self.storage.save(self.records)
                self.storage.log(f"UBAH #{event_id} {kwargs['nama']}")
                return self.records[index]
        raise ValueError("Event tidak ditemukan.")

    def delete(self, event_id):
        """Hapus event berdasarkan ID."""
        before = len(self.records)
        self.records = [row for row in self.records if int(row["id"]) != int(event_id)]
        if len(self.records) == before:
            raise ValueError("Event tidak ditemukan.")
        self.storage.save(self.records)
        self.storage.log(f"HAPUS #{event_id}")

    def get_all(self, *statuses):
        """Semua event, atau hanya yang berstatus tertentu (*statuses)."""
        if not statuses:
            return list(self.records)
        return [row for row in self.records if row.get("status") in statuses]

    def filter(self, **criteria):
        """Saring event berdasarkan kriteria bebas (**kwargs)."""
        return filter_records(self.records, **criteria)

    def search(self, keyword, *fields):
        """Cari event berdasarkan kata kunci."""
        return search_events(self.records, keyword, *fields)

    def sort(self, key="tanggal", reverse=False):
        """Urutkan event berdasarkan kolom tertentu (merge sort)."""
        return merge_sort(self.records, key, reverse)

    def statistics(self):
        """Ringkasan jumlah event per status."""
        return {"total": len(self.records),
                "mendatang": count_by_status(self.records, "Mendatang"),
                "berlangsung": count_by_status(self.records, "Berlangsung"),
                "selesai": count_by_status(self.records, "Selesai")}