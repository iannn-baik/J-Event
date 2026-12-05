"""Model data untuk satu event Jepang."""
from dataclasses import dataclass, asdict, field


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
    poster: str = ""                                # gambar cover
    galeri: list = field(default_factory=list)      # gambar tambahan

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        # Menangani data JSON lama yang belum memiliki poster/galeri.
        data.setdefault("poster", "")
        data.setdefault("galeri", [])
        return cls(**data)