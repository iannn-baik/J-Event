"""Unit test untuk validasi, searching, sorting, dan pengelolaan data."""
import unittest
import tempfile
from pathlib import Path
from modules.storage import Storage
from modules.event_manager import EventManager
from modules.searching import search_events
from modules.sorting import selection_sort
from modules.validation import validate_event

SAMPLE = [
    {"id": 1, "nama": "Anime Day", "kategori": "Anime", "tanggal": "2026-12-20", "lokasi": "Bandar Lampung", "status": "Mendatang"},
    {"id": 2, "nama": "Cosplay Fest", "kategori": "Cosplay", "tanggal": "2026-11-10", "lokasi": "Metro", "status": "Selesai"},
]

class TestJEvent(unittest.TestCase):
    def test_search_by_name(self):
        self.assertEqual(len(search_events(SAMPLE, "anime")), 1)

    def test_search_by_location(self):
        self.assertEqual(len(search_events(SAMPLE, "metro")), 1)

    def test_sort_by_date(self):
        result = selection_sort(SAMPLE, "tanggal")
        self.assertEqual(result[0]["id"], 2)

    def test_validation_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            validate_event({"nama":"","kategori":"Anime","tanggal":"2026-12-20","lokasi":"Bandar Lampung"})

    def test_storage_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            storage = Storage(str(Path(folder) / "events.json"))
            storage.save(SAMPLE)
            self.assertEqual(len(storage.load()), 2)

    def test_manager_add_and_delete(self):
        with tempfile.TemporaryDirectory() as folder:
            manager = EventManager(Storage(str(Path(folder) / "events.json")))
            row = manager.add(nama="Festival Jepang", kategori="Festival",
                tanggal="2026-12-25", waktu="10:00", lokasi="Bandar Lampung",
                deskripsi="Acara budaya Jepang", status="Mendatang")
            self.assertEqual(len(manager.records), 1)
            manager.delete(row["id"])
            self.assertEqual(len(manager.records), 0)

if __name__ == "__main__":
    unittest.main()
