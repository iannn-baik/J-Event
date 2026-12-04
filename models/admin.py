"""Model sederhana untuk autentikasi admin lokal."""

class Admin:
    def __init__(self, username="admin", password="jevent123"):
        self.username = username
        self.password = password

    def authenticate(self, username, password):
        """Memeriksa kredensial admin."""
        return username == self.username and password == self.password
