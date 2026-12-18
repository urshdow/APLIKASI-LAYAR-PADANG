from datetime import datetime
from services.database import Database


class OrderService:
    def __init__(self):
        self.db = Database()

    # FOTO 5: mengambil nomor meja yang berstatus kosong untuk pilihan checkout.
    def ambil_meja_tersedia(self):
        data = self.db.baca_data()
        if self.db.sinkronkan_status_meja(data):
            self.db.simpan_data(data)
        return [(m["id"], m["nomor_meja"], m["status"])
                for m in data["tables"] if m["status"] == "kosong"]

    # FOTO 5: validasi meja/stok, menghitung total, menyimpan pesanan dan metode bayar, lalu menandai meja terisi.
    def buat_pesanan(self, pengguna, table_id, keranjang, metode_pembayaran="tunai"):
        if pengguna is None or pengguna.role != "pembeli":
            print("Hanya pembeli yang boleh membuat pesanan!")
            return None
        if not keranjang:
            print("Keranjang masih kosong!")
            return None
        data = self.db.baca_data()
        self.db.sinkronkan_status_meja(data)
        meja = next((m for m in data["tables"] if m["id"] == table_id), None)
        if meja is None or meja["status"] != "kosong":
            print("Meja tidak tersedia!")
            return None
        total = 0
        detail = []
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
        for menu_id, jumlah, _ in detail:
            menu = next(m for m in data["menus"] if m["id"] == menu_id)
            if "stok" in menu:
                menu["stok"] -= jumlah
        order_id = data["next_ids"]["orders"]
        data["next_ids"]["orders"] += 1
        if metode_pembayaran not in ("tunai", "qris"):
            print("Metode pembayaran tidak valid!")
            return None
        data["orders"].append({"id": order_id, "user_id": pengguna.id, "table_id": table_id,
                                "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "total_harga": total, "status": "menunggu",
                                "sumber": "pembeli",
                                "metode_pembayaran": metode_pembayaran})
        for menu_id, jumlah, subtotal in detail:
            detail_id = data["next_ids"]["order_details"]
            data["next_ids"]["order_details"] += 1
            data["order_details"].append({"id": detail_id, "order_id": order_id,
                                        "menu_id": menu_id, "jumlah": jumlah,
                                        "subtotal": subtotal})
        meja["status"] = "terisi"
        self.db.simpan_data(data)
        print("Pesanan berhasil dibuat!")
        print("ID Pesanan:", order_id)
        print("Total Harga: Rp", total)
        return order_id

    def buat_pesanan_kasir(self, pengguna, keranjang, nama_pelanggan, metode_pembayaran):
        if pengguna is None or pengguna.role != "penjual":
            return None
        if not keranjang or metode_pembayaran not in ("tunai", "qris"):
            return None
        data = self.db.baca_data()
        total = 0
        detail = []
        for menu_id, jumlah in keranjang.items():
            menu = next((m for m in data["menus"] if m["id"] == int(menu_id)), None)
            if menu is None or jumlah <= 0 or jumlah > menu.get("stok", 999999):
                return None
            subtotal = menu["harga"] * jumlah
            total += subtotal
            detail.append((menu["id"], jumlah, subtotal))
        order_id = data["next_ids"]["orders"]
        data["next_ids"]["orders"] += 1
        data["orders"].append({
            "id": order_id, "user_id": pengguna.id, "table_id": None,
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_harga": total, "status": "selesai", "sumber": "kasir",
            "nama_pelanggan": nama_pelanggan.strip() or "Pembeli Kasir",
            "metode_pembayaran": metode_pembayaran
        })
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
        self.db.simpan_data(data)
        return order_id

    def ambil_metode_pembayaran(self, order_id):
        data = self.db.baca_data()
        order = next((o for o in data["orders"] if o["id"] == order_id), None)
        return order.get("metode_pembayaran", "tunai") if order else None

    def ambil_sumber_pesanan(self, order_id):
        data = self.db.baca_data()
        order = next((o for o in data["orders"] if o["id"] == order_id), None)
        return order.get("sumber", "pembeli") if order else None

    def ambil_semua_pesanan(self, pengguna):
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak! Hanya penjual yang boleh melihat pesanan.")
            return []
        data = self.db.baca_data()
        users = {u["id"]: u for u in data["users"]}
        tables = {t["id"]: t for t in data["tables"]}
        rows = [(o["id"], o.get("nama_pelanggan") or users[o["user_id"]]["nama"],
                tables[o["table_id"]]["nomor_meja"] if o.get("table_id") in tables else "Kasir",
                o["tanggal"], o["total_harga"], o["status"])
                for o in data["orders"] if o["user_id"] in users]
        return sorted(rows, reverse=True, key=lambda row: row[0])

    # FOTO 6: mengambil daftar pesanan milik pembeli untuk halaman status pesanan.
    def ambil_pesanan_pembeli(self, pengguna):
        if pengguna is None or pengguna.role != "pembeli":
            print("Akses ditolak! Hanya pembeli yang boleh melihat riwayat pesanan.")
            return []
        data = self.db.baca_data()
        tables = {t["id"]: t for t in data["tables"]}
        rows = [(o["id"], tables[o["table_id"]]["nomor_meja"], o["tanggal"],
                o["total_harga"], o["status"])
                for o in data["orders"] if o["user_id"] == pengguna.id and o["table_id"] in tables]
        return sorted(rows, reverse=True, key=lambda row: row[0])

    def ambil_detail_pesanan(self, pengguna, order_id):
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak! Hanya penjual yang boleh melihat detail pesanan.")
            return []
        data = self.db.baca_data()
        menus = {m["id"]: m for m in data["menus"]}
        return [(menus[d["menu_id"]]["nama_menu"], d["jumlah"], d["subtotal"])
                for d in data["order_details"] if d["order_id"] == order_id and d["menu_id"] in menus]

    # FOTO 6: mengambil nama menu, jumlah, dan subtotal untuk kartu status pesanan.
    def ambil_detail_pesanan_pembeli(self, pengguna, order_id):
        if pengguna is None or pengguna.role != "pembeli":
            return []
        data = self.db.baca_data()
        order = next((o for o in data["orders"]
                    if o["id"] == order_id and o["user_id"] == pengguna.id), None)
        if order is None:
            return []
        menus = {m["id"]: m for m in data["menus"]}
        return [(menus[d["menu_id"]]["nama_menu"], d["jumlah"], d["subtotal"])
                for d in data["order_details"]
                if d["order_id"] == order_id and d["menu_id"] in menus]

    def ubah_status_pesanan(self, pengguna, order_id, status_baru):
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak! Hanya penjual yang boleh mengubah pesanan.")
            return False
        data = self.db.baca_data()
        order = next((o for o in data["orders"] if o["id"] == order_id), None)
        if order is None:
            print("Pesanan tidak ditemukan!")
            return False
        if (order["status"], status_baru) not in (("menunggu", "diproses"), ("diproses", "selesai")):
            print("Perubahan status tidak valid!")
            return False
        order["status"] = status_baru
        self.db.sinkronkan_status_meja(data)
        self.db.simpan_data(data)
        print("Status pesanan berhasil diperbarui!")
        return True
