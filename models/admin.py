"""Model sederhana untuk autentikasi admin lokal."""


class Admin:
    """Akun admin lokal untuk mengakses menu pengelolaan event."""

    def __init__(self, username="admin", password="jevent123"):
        """Simpan kredensial admin."""
        self.username = username
        self.password = password

    def authenticate(self, username, password):
        """Memeriksa kredensial admin; True jika cocok."""
        return username == self.username and password == self.password