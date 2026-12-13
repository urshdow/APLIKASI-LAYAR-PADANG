class User:

    def __init__(self, nama, username, password, role, user_id=None):
        self.id = user_id
        self.nama = nama
        self.username = username
        self.__password = password
        self.role = role

    def tampilkan_password(self):
        return self.__password

class Pembeli(User):

    def __init__(self, nama, username, password, user_id=None):
        super().__init__(nama, username, password, "pembeli", user_id)

    def lihat_menu(self):
        print("Pembeli sedang melihat menu.")

    def tampilkan_dashboard(self):
        print("Menampilkan dashboard pembeli.")


class Penjual(User):

    def __init__(self, nama, username, password, user_id=None):
        super().__init__(nama, username, password, "penjual", user_id)

    def kelola_menu(self):
        print("Penjual sedang mengelola menu.")

    def tampilkan_dashboard(self):
        print("Menampilkan dashboard penjual.")

