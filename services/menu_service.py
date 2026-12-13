from services.database import Database


class MenuService:
    def __init__(self):
        self.db = Database()

    def _boleh_kelola_menu(self, pengguna):
        return pengguna is not None and pengguna.role == "penjual"

    @staticmethod
    def _baris(menu):
        return (menu["id"], menu["nama_menu"], menu["harga"], menu.get("deskripsi"), menu.get("kategori"))

    def tambah_menu(self, pengguna, nama_menu, harga, deskripsi, kategori):
        if not self._boleh_kelola_menu(pengguna):
            print("Akses ditolak! Hanya penjual yang boleh mengelola menu.")
            return False
        data = self.db.baca_data()
        menu_id = data["next_ids"]["menus"]
        data["menus"].append({"id": menu_id, "nama_menu": nama_menu, "harga": harga,
                            "deskripsi": deskripsi, "kategori": kategori, "stok": 50, "gambar": None})
        data["next_ids"]["menus"] += 1
        self.db.simpan_data(data)
        print("Menu berhasil ditambahkan!")
        return True

    def ambil_semua_menu(self):
        return [self._baris(menu) for menu in self.db.baca_data()["menus"]]

    def ambil_gambar_menu(self, menu_id):
        data = self.db.baca_data()
        menu = next((item for item in data["menus"] if item["id"] == menu_id), None)
        return menu.get("gambar") if menu else None

    def ambil_stok_menu(self, menu_id):
        data = self.db.baca_data()
        menu = next((item for item in data["menus"] if item["id"] == menu_id), None)
        return menu.get("stok", 0) if menu else 0

    def ubah_stok(self, pengguna, menu_id, perubahan):
        if not self._boleh_kelola_menu(pengguna):
            return False
        data = self.db.baca_data()
        menu = next((item for item in data["menus"] if item["id"] == menu_id), None)
        if menu is None:
            return False
        stok_baru = menu.get("stok", 0) + perubahan
        if stok_baru < 0:
            return False
        menu["stok"] = stok_baru
        self.db.simpan_data(data)
        return True

    def ubah_menu(self, pengguna, menu_id, nama_menu, harga, deskripsi, kategori):
        if not self._boleh_kelola_menu(pengguna):
            print("Akses ditolak! Hanya penjual yang boleh mengelola menu.")
            return False
        data = self.db.baca_data()
        menu = next((m for m in data["menus"] if m["id"] == menu_id), None)
        if menu is None:
            print("Menu tidak ditemukan!")
            return False
        menu.update(nama_menu=nama_menu, harga=harga, deskripsi=deskripsi, kategori=kategori)
        self.db.simpan_data(data)
        print("Menu berhasil diperbarui!")
        return True

    def hapus_menu(self, pengguna, menu_id):
        if not self._boleh_kelola_menu(pengguna):
            print("Akses ditolak! Hanya penjual yang boleh mengelola menu.")
            return False
        data = self.db.baca_data()
        if not any(m["id"] == menu_id for m in data["menus"]):
            print("Menu tidak ditemukan!")
            return False
        if any(d["menu_id"] == menu_id for d in data["order_details"]):
            raise ValueError("Menu sudah digunakan dalam pesanan.")
        data["menus"] = [m for m in data["menus"] if m["id"] != menu_id]
        self.db.simpan_data(data)
        print("Menu berhasil dihapus!")
        return True
