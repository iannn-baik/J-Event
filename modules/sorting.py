"""Modul pengurutan data event: selection sort (awal) dan merge sort (hasil refactoring)."""


def selection_sort(records, key="tanggal", reverse=False):
    """Selection sort O(n^2). Dipertahankan sebagai pembanding hasil refactoring."""
    result = list(records)  # salinan agar list asli tidak berubah
    for i in range(len(result)):
        selected = i
        for j in range(i + 1, len(result)):
            left = str(result[j].get(key, "")).casefold()
            right = str(result[selected].get(key, "")).casefold()
            if (left > right) if reverse else (left < right):
                selected = j
        result[i], result[selected] = result[selected], result[i]
    return result


def _value(row, key):
    """Nilai pembanding sebuah kolom: angka diurutkan sebagai angka, selain itu sebagai teks."""
    raw = row.get(key, "")
    try:
        return (0, float(raw), "")
    except (TypeError, ValueError):
        return (1, 0.0, str(raw).casefold())


def merge_sort(records, key="tanggal", reverse=False):
    """Merge sort O(n log n) yang stabil; hasil refactoring dari selection_sort."""
    sort_key = lambda row: _value(row, key)  # lambda pengambil nilai kolom

    def split(items):
        """Bagi dua secara rekursif lalu gabungkan hasilnya."""
        if len(items) <= 1:
            return items
        mid = len(items) // 2
        return merge(split(items[:mid]), split(items[mid:]))

    def merge(left, right):
        """Gabungkan dua list terurut; `<=`/`>=` menjaga urutan awal data yang sama (stabil)."""
        merged, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            a, b = sort_key(left[i]), sort_key(right[j])
            if (a >= b) if reverse else (a <= b):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        return merged + left[i:] + right[j:]

    return split(list(records))