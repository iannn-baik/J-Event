"""Model data untuk satu event Jepang."""
from dataclasses import dataclass, asdict


@dataclass
class Event:
    id: int
    nama: str
    kategori: str
    tanggal: str
    waktu: str
    lokasi: str
    deskripsi: str
    status: str = "Mendatang"
    poster: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        # Menangani data JSON lama yang belum memiliki poster.
        data.setdefault("poster", "")
        return cls(**data)