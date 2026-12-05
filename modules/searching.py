"""Modul pencarian data event (linear search berdasarkan kata kunci)."""

DEFAULT_FIELDS = ("nama", "kategori", "lokasi")


def search_events(records, keyword, *fields):
    """Mengembalikan event yang field-nya memuat kata kunci. `*fields` menentukan kolom yang dicari."""
    fields = fields or DEFAULT_FIELDS
    keyword = str(keyword).casefold().strip()  # sekali saja di luar loop (hasil refactoring)
    if not keyword:
        return list(records)
    return [row for row in records
            if any(keyword in str(row.get(field, "")).casefold() for field in fields)]