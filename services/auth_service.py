from services.user_service import UserService
from models.user import Pembeli, Penjual


class AuthService:

    def __init__(self):
        self.user_service = UserService()

    # FOTO 1: memeriksa kredensial dan membentuk objek Pembeli/Penjual sesuai role akun.
    def login(self, username, password):

        data_user = self.user_service.login(username, password)

        if data_user is None:
            print("Username atau password salah!")
            return None

        # Mengambil data dari database
        user_id = data_user[0]
        nama = data_user[1]
        username = data_user[2]
        password = data_user[3]
        role = data_user[4]

        # Membuat objek berdasarkan role
        if role == "pembeli":

            pengguna = Pembeli(
                nama, username, password, user_id
            )

        elif role == "penjual":

            pengguna = Penjual(
                nama, username, password, user_id
            )

        else:
            print("Role pengguna tidak dikenali!")
            return None

        print("Login berhasil!")

        return pengguna
