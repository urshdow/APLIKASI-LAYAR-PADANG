# Ambil datetime untuk catat tanggal dan jam pesanan
from datetime import datetime
# Ambil kelas Database untuk baca dan simpan data
from services.database import Database


# Bagian untuk mengatur pesanan dan meja
class OrderService:
    # Siapkan koneksi ke database
    def __init__(self):
        self.db = Database()

    # Ambil daftar meja yang masih kosong
    def ambil_meja_tersedia(self):
        data = self.db.baca_data()
        # Perbarui status meja dulu kalau ada yang berubah
        if self.db.sinkronkan_status_meja(data):
            self.db.simpan_data(data)
        return [(m["id"], m["nomor_meja"], m["status"])
                for m in data["tables"] if m["status"] == "kosong"]

    # Buat pesanan baru dari pembeli (pakai nomor meja)
    def buat_pesanan(self, pengguna, table_id, keranjang, metode_pembayaran="tunai"):
        # Pastikan yang pesan adalah pembeli
        if pengguna is None or pengguna.role != "pembeli":
            print("Hanya pembeli yang boleh membuat pesanan!")
            return None
        # Pastikan keranjang tidak kosong
        if not keranjang:
            print("Keranjang masih kosong!")
            return None
        data = self.db.baca_data()
        # Cek apakah meja yang dipilih masih kosong
        self.db.sinkronkan_status_meja(data)
        meja = next((m for m in data["tables"] if m["id"] == table_id), None)
        if meja is None or meja["status"] != "kosong":
            print("Meja tidak tersedia!")
            return None
        total = 0
        detail = []
        # Cek tiap menu di keranjang, cek stok, lalu hitung total harga
        for menu_id, jumlah in keranjang.items():
            if jumlah <= 0:
                print("Jumlah pesanan tidak valid!")
                return None
            menu = next((m for m in data["menus"] if m["id"] == int(menu_id)), None)
            if menu is None:
                print("Menu tidak ditemukan!")
                return None
            if jumlah > menu.get("stok", 999999):
                print(f"Stok {menu['nama_menu']} tidak mencukupi!")
                return None
            subtotal = menu["harga"] * jumlah
            total += subtotal
            detail.append((int(menu_id), jumlah, subtotal))
        # Kurangi stok menu yang sudah dipesan
        for menu_id, jumlah, _ in detail:
            menu = next(m for m in data["menus"] if m["id"] == menu_id)
            if "stok" in menu:
                menu["stok"] -= jumlah
        # Buat ID pesanan baru
        order_id = data["next_ids"]["orders"]
        data["next_ids"]["orders"] += 1
        # Pastikan metode pembayaran valid
        if metode_pembayaran not in ("tunai", "qris"):
            print("Metode pembayaran tidak valid!")
            return None
        # Simpan data pesanan utama dengan status awal "menunggu"
        data["orders"].append({"id": order_id, "user_id": pengguna.id, "table_id": table_id,
                                "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "total_harga": total, "status": "menunggu",
                                "sumber": "pembeli",
                                "metode_pembayaran": metode_pembayaran})
        # Simpan rincian menu yang dipesan satu per satu
        for menu_id, jumlah, subtotal in detail:
            detail_id = data["next_ids"]["order_details"]
            data["next_ids"]["order_details"] += 1
            data["order_details"].append({"id": detail_id, "order_id": order_id,
                                        "menu_id": menu_id, "jumlah": jumlah,
                                        "subtotal": subtotal})
        # Ubah status meja jadi "terisi" lalu simpan data
        meja["status"] = "terisi"
        self.db.simpan_data(data)
        print("Pesanan berhasil dibuat!")
        print("ID Pesanan:", order_id)
        print("Total Harga: Rp", total)
        return order_id

    # Buat pesanan langsung dari kasir cepat (khusus penjual, tanpa meja)
    def buat_pesanan_kasir(self, pengguna, keranjang, nama_pelanggan, metode_pembayaran):
        # Hanya penjual yang boleh pakai fitur kasir cepat
        if pengguna is None or pengguna.role != "penjual":
            return None
        if not keranjang or metode_pembayaran not in ("tunai", "qris"):
            return None
        data = self.db.baca_data()
        total = 0
        detail = []
        # Cek tiap menu, stok, dan hitung total harga
        for menu_id, jumlah in keranjang.items():
            menu = next((m for m in data["menus"] if m["id"] == int(menu_id)), None)
            if menu is None or jumlah <= 0 or jumlah > menu.get("stok", 999999):
                return None
            subtotal = menu["harga"] * jumlah
            total += subtotal
            detail.append((menu["id"], jumlah, subtotal))
        # Buat ID pesanan baru
        order_id = data["next_ids"]["orders"]
        data["next_ids"]["orders"] += 1
        # Simpan pesanan kasir dengan status langsung "selesai"
        data["orders"].append({
            "id": order_id, "user_id": pengguna.id, "table_id": None,
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_harga": total, "status": "selesai", "sumber": "kasir",
            "nama_pelanggan": nama_pelanggan.strip() or "Pembeli Kasir",
            "metode_pembayaran": metode_pembayaran
        })
        # Simpan rincian menu dan kurangi stoknya
        for menu_id, jumlah, subtotal in detail:
            detail_id = data["next_ids"]["order_details"]
            data["next_ids"]["order_details"] += 1
            data["order_details"].append({
                "id": detail_id, "order_id": order_id, "menu_id": menu_id,
                "jumlah": jumlah, "subtotal": subtotal
            })
            menu = next(m for m in data["menus"] if m["id"] == menu_id)
            if "stok" in menu:
                menu["stok"] -= jumlah
        # Simpan semua perubahan ke database
        self.db.simpan_data(data)
        return order_id

    # Cek metode pembayaran yang dipakai pesanan
    def ambil_metode_pembayaran(self, order_id):
        data = self.db.baca_data()
        order = next((o for o in data["orders"] if o["id"] == order_id), None)
        return order.get("metode_pembayaran", "tunai") if order else None

    # Cek pesanan berasal dari pembeli atau kasir
    def ambil_sumber_pesanan(self, order_id):
        data = self.db.baca_data()
        order = next((o for o in data["orders"] if o["id"] == order_id), None)
        return order.get("sumber", "pembeli") if order else None

    # Ambil semua daftar pesanan untuk dilihat penjual
    def ambil_semua_pesanan(self, pengguna):
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak! Hanya penjual yang boleh melihat pesanan.")
            return []
        data = self.db.baca_data()
        # Siapkan data user dan meja agar mudah dicari
        users = {u["id"]: u for u in data["users"]}
        tables = {t["id"]: t for t in data["tables"]}
        # Susun daftar pesanan; kalau tanpa meja tampilkan "Kasir"
        rows = [(o["id"], o.get("nama_pelanggan") or users[o["user_id"]]["nama"],
                tables[o["table_id"]]["nomor_meja"] if o.get("table_id") in tables else "Kasir",
                o["tanggal"], o["total_harga"], o["status"])
                for o in data["orders"] if o["user_id"] in users]
        # Urutkan dari pesanan terbaru
        return sorted(rows, reverse=True, key=lambda row: row[0])

    # Ambil riwayat pesanan milik pembeli yang sedang login
    def ambil_pesanan_pembeli(self, pengguna):
        if pengguna is None or pengguna.role != "pembeli":
            print("Akses ditolak! Hanya pembeli yang boleh melihat riwayat pesanan.")
            return []
        data = self.db.baca_data()
        tables = {t["id"]: t for t in data["tables"]}
        # Ambil pesanan yang hanya milik pembeli ini saja
        rows = [(o["id"], tables[o["table_id"]]["nomor_meja"], o["tanggal"],
                o["total_harga"], o["status"])
                for o in data["orders"] if o["user_id"] == pengguna.id and o["table_id"] in tables]
        # Urutkan dari pesanan terbaru
        return sorted(rows, reverse=True, key=lambda row: row[0])

    # Ambil rincian menu yang dipesan pada satu pesanan (khusus penjual)
    def ambil_detail_pesanan(self, pengguna, order_id):
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak! Hanya penjual yang boleh melihat detail pesanan.")
            return []
        data = self.db.baca_data()
        menus = {m["id"]: m for m in data["menus"]}
        return [(menus[d["menu_id"]]["nama_menu"], d["jumlah"], d["subtotal"])
                for d in data["order_details"] if d["order_id"] == order_id and d["menu_id"] in menus]

    # Ambil rincian menu pada pesanan milik pembeli itu sendiri
    def ambil_detail_pesanan_pembeli(self, pengguna, order_id):
        if pengguna is None or pengguna.role != "pembeli":
            return []
        data = self.db.baca_data()
        # Pastikan pesanan ini memang punya si pembeli
        order = next((o for o in data["orders"]
                    if o["id"] == order_id and o["user_id"] == pengguna.id), None)
        if order is None:
            return []
        menus = {m["id"]: m for m in data["menus"]}
        return [(menus[d["menu_id"]]["nama_menu"], d["jumlah"], d["subtotal"])
                for d in data["order_details"]
                if d["order_id"] == order_id and d["menu_id"] in menus]

    # Ubah status pesanan: menunggu -> diproses -> selesai (khusus penjual)
    def ubah_status_pesanan(self, pengguna, order_id, status_baru):
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak! Hanya penjual yang boleh mengubah pesanan.")
            return False
        data = self.db.baca_data()
        order = next((o for o in data["orders"] if o["id"] == order_id), None)
        if order is None:
            print("Pesanan tidak ditemukan!")
            return False
        # Pastikan urutan perubahan status benar (tidak boleh lompat atau mundur)
        if (order["status"], status_baru) not in (("menunggu", "diproses"), ("diproses", "selesai")):
            print("Perubahan status tidak valid!")
            return False
        # Update status pesanan, rapikan status meja, lalu simpan
        order["status"] = status_baru
        self.db.sinkronkan_status_meja(data)
        self.db.simpan_data(data)
        print("Status pesanan berhasil diperbarui!")
        return True
