"""Modul pengolahan data: agregasi dengan *args dan penyaringan dengan **kwargs + lambda."""


def count_by_status(records, *statuses):
    """Menghitung event yang statusnya ada di `*statuses` (jumlah argumen bebas)."""
    return sum(1 for row in records if row.get("status") in statuses)


def filter_records(records, **criteria):
    """Menyaring data dengan kriteria bebas (**kwargs), mis. kategori="Cosplay", status="Selesai"."""
    match = lambda row: all(str(row.get(key, "")).casefold() == str(value).casefold()
                            for key, value in criteria.items() if value)
    return list(filter(match, records))