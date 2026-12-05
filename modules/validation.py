"""Modul validasi input event. Memakai `raise` dan `assert` untuk membatasi input."""
from datetime import datetime

REQUIRED_FIELDS = ("nama", "kategori", "tanggal", "lokasi")  # field wajib diisi
VALID_STATUS = ("Mendatang", "Berlangsung", "Selesai")


def validate_event(data):
    """Memeriksa data event; melempar ValueError jika tidak valid, True jika lolos."""
    assert isinstance(data, dict), "Data event harus berupa dictionary."
    for field in REQUIRED_FIELDS:
        if not str(data.get(field, "")).strip():
            raise ValueError(f"{field.capitalize()} wajib diisi.")
    try:
        datetime.strptime(data["tanggal"], "%Y-%m-%d")
    except ValueError:
        raise ValueError("Tanggal harus menggunakan format YYYY-MM-DD.")
    if data.get("waktu"):
        try:
            datetime.strptime(data["waktu"], "%H:%M")
        except ValueError:
            raise ValueError("Waktu harus menggunakan format HH:MM, misalnya 10:00.")
    if data.get("status") and data["status"] not in VALID_STATUS:
        raise ValueError(f"Status harus salah satu dari: {', '.join(VALID_STATUS)}.")
    return True