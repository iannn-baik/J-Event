"""Algoritma pencarian linear untuk data event."""

def search_events(records, keyword, fields=("nama", "kategori", "lokasi")):
    """Mengembalikan event yang mengandung kata kunci pada field tertentu."""
    keyword = str(keyword).casefold().strip()
    if not keyword:
        return list(records)
    results = []
    for record in records:
        if any(keyword in str(record.get(field, "")).casefold() for field in fields):
            results.append(record)
    return results
