"""Logika pengelolaan event yang terpisah dari antarmuka."""
from models.event import Event
from modules.storage import Storage
from modules.validation import validate_event
from modules.searching import search_events
from modules.sorting import selection_sort


class EventManager:
    def __init__(self, storage=None):
        self.storage = storage or Storage()
        self.records = [
            Event.from_dict(row).to_dict()
            for row in self.storage.load()
        ]

    def _next_id(self):
        return max(
            (int(row.get("id", 0)) for row in self.records),
            default=0
        ) + 1

    def add(self, **kwargs):
        validate_event(kwargs)

        event = Event(id=self._next_id(), **kwargs)
        self.records.append(event.to_dict())
        self.storage.save(self.records)

        return event.to_dict()

    def update(self, event_id, **kwargs):
        validate_event(kwargs)

        for index, row in enumerate(self.records):
            if int(row["id"]) == int(event_id):
                self.records[index] = Event(
                    id=int(event_id),
                    **kwargs
                ).to_dict()

                self.storage.save(self.records)
                return self.records[index]

        raise ValueError("Event tidak ditemukan.")

    def delete(self, event_id):
        before = len(self.records)

        self.records = [
            row for row in self.records
            if int(row["id"]) != int(event_id)
        ]

        if len(self.records) == before:
            raise ValueError("Event tidak ditemukan.")

        self.storage.save(self.records)

    def get_all(self, *statuses):
        if not statuses:
            return list(self.records)

        return [
            row for row in self.records
            if row.get("status") in statuses
        ]

    def filter(self, **criteria):
        result = self.records

        for key, value in criteria.items():
            if value:
                result = [
                    row for row in result
                    if str(row.get(key, "")).casefold()
                    == str(value).casefold()
                ]

        return result

    def search(self, keyword):
        return search_events(self.records, keyword)

    def sort(self, key="tanggal", reverse=False):
        return selection_sort(self.records, key, reverse)

    def statistics(self):
        return {
            "total": len(self.records),
            "mendatang": len(self.get_all("Mendatang")),
            "berlangsung": len(self.get_all("Berlangsung")),
            "selesai": len(self.get_all("Selesai"))
        }