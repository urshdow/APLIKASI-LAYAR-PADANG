from services.database import Database


class UserService:
    def __init__(self):
        self.db = Database()                                                   # Siapkan akses untuk membaca dan menyimpan data pengguna.

    def tambah_user(self, nama, username, password, role):
        data = self.db.baca_data()                                                  # Baca data pengguna yang tersimpan.
        if any(user["username"] == username for user in data["users"]):             # Periksa apakah username sudah digunakan.
            raise ValueError("Username sudah digunakan!")                           # Hentikan pendaftaran jika username duplikat.
        user_id = data["next_ids"]["users"]                                         # Ambil ID yang akan dipakai pengguna baru.
        data["users"].append({"id": user_id, "nama": nama, "username": username,
                            "password": password, "role": role})                    # Tambahkan data pengguna ke daftar.
        data["next_ids"]["users"] += 1                                              # Siapkan ID berbeda untuk pengguna berikutnya.
        self.db.simpan_data(data)                                                   # Simpan perubahan ke file JSON.
        print("Pengguna berhasil didaftarkan!")

    def ambil_semua_user(self):
        data = self.db.baca_data()                                                  # Baca daftar pengguna dari database.
        return [(u["id"], u["nama"], u["username"], u["password"], u["role"])
                for u in data["users"]]                                          # Kembalikan tiap pengguna dengan urutan data yang sama.

    def login(self, username, password):
        data = self.db.baca_data()  # Baca daftar akun yang tersimpan.
        user = next((u for u in data["users"]
                    if u["username"] == username and u["password"] == password), None)  # Cari akun yang cocok; hasilnya None jika tidak ditemukan.
        if user is None:                                                                # Periksa apakah akun tidak ditemukan.
            return None  # Beri tahu pemanggil bahwa login gagal.
        return (user["id"], user["nama"], user["username"], user["password"], user["role"])  # Urutan data: ID, nama, username, password, role.

    def ambil_user_berdasarkan_id(self, user_id):
        data = self.db.baca_data()                                              # Baca semua data pengguna.
        user = next((u for u in data["users"] if u["id"] == user_id), None)     # Cari pengguna dengan ID yang diminta.
        if user is None:                                                        # Periksa apakah ID tidak ditemukan.
            return None                                                         # Beri tahu pemanggil bahwa pengguna tidak ada.
        return (user["id"], user["nama"], user["username"], user["password"], user["role"])  # Urutan data: ID, nama, username, password, role.
