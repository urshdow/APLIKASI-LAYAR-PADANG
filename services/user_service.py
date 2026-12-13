from services.database import Database


class UserService:
    def __init__(self):
        self.db = Database()

    def tambah_user(self, nama, username, password, role):
        data = self.db.baca_data()
        if any(user["username"] == username for user in data["users"]):
            raise ValueError("Username sudah digunakan!")
        user_id = data["next_ids"]["users"]
        data["users"].append({"id": user_id, "nama": nama, "username": username,
                              "password": password, "role": role})
        data["next_ids"]["users"] += 1
        self.db.simpan_data(data)
        print("Pengguna berhasil didaftarkan!")

    def ambil_semua_user(self):
        data = self.db.baca_data()
        return [(u["id"], u["nama"], u["username"], u["password"], u["role"])
                for u in data["users"]]

    def login(self, username, password):
        data = self.db.baca_data()
        user = next((u for u in data["users"]
                     if u["username"] == username and u["password"] == password), None)
        if user is None:
            return None
        return (user["id"], user["nama"], user["username"], user["password"], user["role"])

    def ambil_user_berdasarkan_id(self, user_id):
        data = self.db.baca_data()
        user = next((u for u in data["users"] if u["id"] == user_id), None)
        if user is None:
            return None
        return (user["id"], user["nama"], user["username"], user["password"], user["role"])
