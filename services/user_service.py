from services.database import Database


class UserService:
    def __init__(self):
        # Siapkan alat untuk membaca dan menyimpan data pengguna.
        self.db = Database()

    def tambah_user(self, nama, username, password, role):
        # Ambil data terbaru sebelum menambahkan pengguna.
        data = self.db.baca_data()
        # Tolak pendaftaran jika username sudah dipakai pengguna lain.
        if any(user["username"] == username for user in data["users"]):
            raise ValueError("Username sudah digunakan!")
        # Ambil ID berikutnya, lalu masukkan data pengguna ke daftar.
        user_id = data["next_ids"]["users"]
        data["users"].append({"id": user_id, "nama": nama, "username": username,
                            "password": password, "role": role})
        # Naikkan ID agar pengguna berikutnya mendapat nomor yang berbeda.
        data["next_ids"]["users"] += 1
        # Simpan perubahan ke file JSON.
        self.db.simpan_data(data)
        print("Pengguna berhasil didaftarkan!")

    def ambil_semua_user(self):
        # Ambil semua pengguna dan susun masing-masing menjadi tuple/kelompok data.
        data = self.db.baca_data()
        return [(u["id"], u["nama"], u["username"], u["password"], u["role"])
                for u in data["users"]]

    def login(self, username, password):
        # Cari pengguna yang username dan password-nya sama dengan masukan.
        data = self.db.baca_data()
        user = next((u for u in data["users"]
                    if u["username"] == username and u["password"] == password), None)
        # None berarti tidak ada pengguna yang cocok.
        if user is None:
            return None
        # Kembalikan data pengguna dalam urutan yang dipakai AuthService.
        return (user["id"], user["nama"], user["username"], user["password"], user["role"])

    def ambil_user_berdasarkan_id(self, user_id):
        # Cari pengguna yang ID-nya sama dengan ID yang diminta.
        data = self.db.baca_data()
        user = next((u for u in data["users"] if u["id"] == user_id), None)
        # Kembalikan None jika ID tersebut tidak ditemukan.
        if user is None:
            return None
        # Kembalikan data pengguna dalam bentuk tuple.
        return (user["id"], user["nama"], user["username"], user["password"], user["role"])
