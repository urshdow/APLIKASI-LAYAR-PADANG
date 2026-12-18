from services.user_service import UserService
from models.user import Pembeli, Penjual


class AuthService:

    def __init__(self):
        # Hubungkan layanan login dengan layanan yang membaca data pengguna.
        self.user_service = UserService()

    # FOTO 1: memeriksa kredensial dan membentuk objek Pembeli/Penjual sesuai role akun.
    def login(self, username, password):
        # Minta UserService memeriksa username dan password.
        data_user = self.user_service.login(username, password)

        # Jika data tidak ditemukan, login gagal dan proses dihentikan.
        if data_user is None:
            print("Username atau password salah!")
            return None

        # Ambil setiap bagian data dari tuple yang dikembalikan UserService.
        user_id = data_user[0]
        nama = data_user[1]
        username = data_user[2]
        password = data_user[3]
        role = data_user[4]

        # Buat jenis objek pengguna sesuai perannya di aplikasi.
        if role == "pembeli":

            pengguna = Pembeli(
                nama, username, password, user_id
            )

        elif role == "penjual":

            pengguna = Penjual(
                nama, username, password, user_id
            )

        else:
            # Tolak login jika role di data bukan salah satu role yang dikenal.
            print("Role pengguna tidak dikenali!")
            return None

        # Beri tahu bahwa login berhasil dan kembalikan objek pengguna.
        print("Login berhasil!")

        return pengguna
