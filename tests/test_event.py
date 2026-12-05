"""Unit test (unittest) untuk validasi, searching, sorting, analitik, storage, dan manager."""
import json
import tempfile
import unittest
from pathlib import Path

from modules.analytics import count_by_status, filter_records
from modules.event_manager import EventManager
from modules.searching import search_events
from modules.sorting import merge_sort, selection_sort
from modules.storage import Storage
from modules.validation import validate_event

SAMPLE = [
    {"id": 1, "nama": "Anime Day", "kategori": "Anime", "tanggal": "2026-12-20", "lokasi": "Bandar Lampung", "status": "Mendatang"},
    {"id": 2, "nama": "Cosplay Fest", "kategori": "Cosplay", "tanggal": "2026-11-10", "lokasi": "Metro", "status": "Selesai"},
    {"id": 10, "nama": "Origami", "kategori": "Kompetisi", "tanggal": "2026-11-10", "lokasi": "Pringsewu", "status": "Selesai"},
]
VALID = dict(nama="Festival Jepang", kategori="Festival", tanggal="2026-12-25", waktu="10:00",
             lokasi="Bandar Lampung", deskripsi="Acara budaya Jepang", status="Mendatang")


class TestJEvent(unittest.TestCase):
    """Pengujian logika data, terpisah dari UI."""

    def test_search_by_name(self):
        """Pencarian kata kunci pada kolom nama."""
        self.assertEqual(len(search_events(SAMPLE, "anime")), 1)

    def test_search_by_location_with_args(self):
        """Pencarian dengan *fields menentukan kolom yang dicari."""
        self.assertEqual(len(search_events(SAMPLE, "metro", "lokasi")), 1)
        self.assertEqual(len(search_events(SAMPLE, "metro", "nama")), 0)

    def test_sort_by_date(self):
        """Pengurutan berdasarkan tanggal (terlama dulu)."""
        self.assertEqual(merge_sort(SAMPLE, "tanggal")[0]["id"], 2)

    def test_merge_sort_is_stable_and_matches_selection_sort(self):
        """Merge sort stabil dan hasilnya sama dengan selection sort."""
        self.assertEqual([r["id"] for r in merge_sort(SAMPLE, "tanggal")], [2, 10, 1])  # 2 sebelum 10 (stabil)
        self.assertEqual(merge_sort(SAMPLE, "nama"), selection_sort(SAMPLE, "nama"))

    def test_sort_numeric_id_and_reverse(self):
        """ID diurutkan sebagai angka, termasuk urutan menurun."""
        self.assertEqual([r["id"] for r in merge_sort(SAMPLE, "id")], [1, 2, 10])
        self.assertEqual([r["id"] for r in merge_sort(SAMPLE, "id", reverse=True)], [10, 2, 1])

    def test_validation_rejects_empty_name(self):
        """Field wajib kosong ditolak (raise ValueError)."""
        with self.assertRaises(ValueError):
            validate_event({**VALID, "nama": ""})

    def test_validation_rejects_bad_date_time_status(self):
        """Format tanggal/waktu dan status yang salah ditolak."""
        for bad in ({"tanggal": "25-12-2026"}, {"waktu": "10.00"}, {"status": "Batal"}):
            with self.assertRaises(ValueError):
                validate_event({**VALID, **bad})

    def test_count_by_status_args_and_filter_kwargs(self):
        """Agregasi dengan *args dan penyaringan dengan **kwargs."""
        self.assertEqual(count_by_status(SAMPLE, "Selesai"), 2)
        self.assertEqual(count_by_status(SAMPLE, "Selesai", "Mendatang"), 3)
        self.assertEqual(len(filter_records(SAMPLE, kategori="cosplay", status="Selesai")), 1)

    def test_storage_round_trip(self):
        """Data yang disimpan dapat dimuat kembali."""
        with tempfile.TemporaryDirectory() as folder:
            storage = Storage(str(Path(folder) / "events.json"))
            storage.save(SAMPLE)
            self.assertEqual(len(storage.load()), 3)

    def test_storage_corrupt_or_missing_file_does_not_crash(self):
        """File rusak/hilang ditangani tanpa crash."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "events.json"
            storage = Storage(str(path))
            path.write_text("{ bukan json", encoding="utf-8")
            self.assertEqual(storage.load(), [])          # ValueError ditangani
            path.unlink()
            self.assertEqual(storage.load(), [])          # FileNotFoundError ditangani

    def test_manager_skips_broken_rows(self):
        """Baris data rusak dilewati saat memuat."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "events.json"
            path.write_text(json.dumps([{"id": 1}, "rusak"]), encoding="utf-8")
            self.assertEqual(EventManager(Storage(str(path))).records, [])

    def test_manager_add_update_delete_and_log(self):
        """Alur tambah, ubah, hapus, dan pencatatan log."""
        with tempfile.TemporaryDirectory() as folder:
            manager = EventManager(Storage(str(Path(folder) / "events.json")))
            row = manager.add(**VALID)
            self.assertEqual(len(manager.records), 1)
            manager.update(row["id"], **{**VALID, "nama": "Festival Baru"})
            self.assertEqual(manager.records[0]["nama"], "Festival Baru")
            manager.delete(row["id"])
            self.assertEqual(len(manager.records), 0)
            self.assertEqual(len((Path(folder) / "activity.log").read_text(encoding="utf-8").splitlines()), 3)


if __name__ == "__main__":
    unittest.main()