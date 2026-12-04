
from datetime import datetime

REQUIRED_FIELDS = ("nama", "kategori", "tanggal", "lokasi")

def validate_event(data):
    for field in REQUIRED_FIELDS:
        if not str(data.get(field, "")).strip():
            raise ValueError(f"{field.capitalize()} wajib diisi.")

    try:
        datetime.strptime(data["tanggal"], "%Y-%m-%d")
    except ValueError:
        raise ValueError("Tanggal harus menggunakan format YYYY-MM-DD.")

    return True
