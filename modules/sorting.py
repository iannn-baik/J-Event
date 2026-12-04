"""Algoritma sorting selection sort untuk tabel event."""

def selection_sort(records, key="tanggal", reverse=False):
    """Mengurutkan data tanpa mengubah list asli."""
    result = list(records)
    for i in range(len(result)):
        selected = i
        for j in range(i + 1, len(result)):
            left = str(result[j].get(key, "")).casefold()
            right = str(result[selected].get(key, "")).casefold()
            if (left > right) if reverse else (left < right):
                selected = j
        result[i], result[selected] = result[selected], result[i]
    return result
