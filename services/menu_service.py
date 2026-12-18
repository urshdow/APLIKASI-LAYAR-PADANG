# Ambil kelas Database untuk baca dan simpan data
from services.database import Database


# Bagian untuk mengatur data menu
class MenuService:
    # Siapkan koneksi ke database
    def __init__(self):
        self.db = Database()

    # Cek apakah pengguna adalah penjual
    def _boleh_kelola_menu(self, pengguna):
        return pengguna is not None and pengguna.role == "penjual"

    # Ambil data penting menu untuk ditampilkan
    @staticmethod
    def _baris(menu):
        return (menu["id"], menu["nama_menu"], menu["harga"], menu.get("deskripsi"), menu.get("kategori"))

    # Tambah menu baru (khusus penjual)
    def tambah_menu(self, pengguna, nama_menu, harga, deskripsi, kategori):
        # Tolak kalau bukan penjual
        if not self._boleh_kelola_menu(pengguna):
            print("Akses ditolak! Hanya penjual yang boleh mengelola menu.")
            return False
        # Baca data dari database
        data = self.db.baca_data()
        # Ambil ID baru untuk menu
        menu_id = data["next_ids"]["menus"]
        # Masukkan menu baru dengan stok awal 50
        data["menus"].append({"id": menu_id, "nama_menu": nama_menu, "harga": harga,
                            "deskripsi": deskripsi, "kategori": kategori, "stok": 50})
        # Naikkan angka ID untuk menu berikutnya
        data["next_ids"]["menus"] += 1
        # Simpan data ke database
        self.db.simpan_data(data)
        print("Menu berhasil ditambahkan!")
        return True

    # Ambil semua daftar menu
    def ambil_semua_menu(self):
        return [self._baris(menu) for menu in self.db.baca_data()["menus"]]

    # Ambil gambar menu berdasarkan ID
    def ambil_gambar_menu(self, menu_id):
        data = self.db.baca_data()
        # Cari menu yang ID-nya cocok
        menu = next((item for item in data["menus"] if item["id"] == menu_id), None)
        return menu.get("gambar") if menu else None

    # Cek sisa stok menu berdasarkan ID
    def ambil_stok_menu(self, menu_id):
        data = self.db.baca_data()
        menu = next((item for item in data["menus"] if item["id"] == menu_id), None)
        return menu.get("stok", 0) if menu else 0

    # Tambah atau kurangi stok menu
    def ubah_stok(self, pengguna, menu_id, perubahan):
        # Pastikan hanya penjual yang bisa ubah stok
        if not self._boleh_kelola_menu(pengguna):
            return False
        data = self.db.baca_data()
        menu = next((item for item in data["menus"] if item["id"] == menu_id), None)
        if menu is None:
            return False
        # Hitung stok baru dan pastikan tidak minus
        stok_baru = menu.get("stok", 0) + perubahan
        if stok_baru < 0:
            return False
        # Update stok lalu simpan
        menu["stok"] = stok_baru
        self.db.simpan_data(data)
        return True

    # Ubah data menu yang sudah ada (khusus penjual)
    def ubah_menu(self, pengguna, menu_id, nama_menu, harga, deskripsi, kategori):
        if not self._boleh_kelola_menu(pengguna):
            print("Akses ditolak! Hanya penjual yang boleh mengelola menu.")
            return False
        data = self.db.baca_data()
        menu = next((m for m in data["menus"] if m["id"] == menu_id), None)
        if menu is None:
            print("Menu tidak ditemukan!")
            return False
        # Ganti isi menu dengan data yang baru
        menu.update(nama_menu=nama_menu, harga=harga, deskripsi=deskripsi, kategori=kategori)
        self.db.simpan_data(data)
        print("Menu berhasil diperbarui!")
        return True

    # Hapus menu kalau belum pernah dipesan
    def hapus_menu(self, pengguna, menu_id):
        if not self._boleh_kelola_menu(pengguna):
            print("Akses ditolak! Hanya penjual yang boleh mengelola menu.")
            return False
        data = self.db.baca_data()
        # Cek apakah menu ada
        if not any(m["id"] == menu_id for m in data["menus"]):
            print("Menu tidak ditemukan!")
            return False
        # Jangan hapus kalau menu sudah pernah ada di pesanan
        if any(d["menu_id"] == menu_id for d in data["order_details"]):
            raise ValueError("Menu sudah digunakan dalam pesanan.")
        # Hapus menu dari daftar lalu simpan
        data["menus"] = [m for m in data["menus"] if m["id"] != menu_id]
        self.db.simpan_data(data)
        print("Menu berhasil dihapus!")
        return True
