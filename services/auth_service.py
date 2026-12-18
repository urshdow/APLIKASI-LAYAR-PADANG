from services.user_service import UserService
from models.user import Pembeli, Penjual


class AuthService:

    def __init__(self):
        self.user_service = UserService()                           # Siapkan layanan untuk memeriksa akun pengguna.

    def login(self, username, password):                            # Periksa akun dan buat objek Pembeli atau Penjual sesuai role.
        data_user = self.user_service.login(username, password)     # Minta UserService mencocokkan username dan password.

        if data_user is None:                                       # Jika akun tidak ditemukan, login gagal.
            print("Username atau password salah!")
            return None

        user_id = data_user[0]                                      # Ambil ID pengguna.
        nama = data_user[1]                                         # Ambil nama pengguna.
        username = data_user[2]                                     # Ambil username pengguna.
        password = data_user[3]                                     # Ambil password pengguna.
        role = data_user[4]                                         # Ambil peran pengguna di aplikasi.

        if role == "pembeli":                                       # Jika rolenya pembeli, buat objek Pembeli.

            pengguna = Pembeli(
                nama, username, password, user_id
            )

        elif role == "penjual":                                     # Jika rolenya penjual, buat objek Penjual.

            pengguna = Penjual(
                nama, username, password, user_id
            )

        else:                                                       # Tolak akun jika rolenya tidak dikenali.
            print("Role pengguna tidak dikenali!")
            return None

        print("Login berhasil!")

        return pengguna                                             # Kembalikan objek pengguna yang berhasil login.
