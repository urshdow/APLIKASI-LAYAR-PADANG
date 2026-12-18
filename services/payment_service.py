# Ambil kelas Database untuk baca dan simpan data
from services.database import Database
# Ambil datetime untuk cek tanggal hari ini
from datetime import datetime
# Ambil modul csv dan os untuk simpan laporan ke file Excel/CSV
import csv
import os


# Bagian untuk proses pembayaran dan laporan penjualan
class PaymentService:
    # Siapkan koneksi ke database
    def __init__(self):
        self.db = Database()

    # Proses bayar pesanan yang sudah selesai (khusus penjual)
    def proses_pembayaran(self, pengguna, order_id, metode_pembayaran, jumlah_bayar):
        # Cek apakah yang memproses adalah penjual
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak!")
            return False
        # Metode bayar hanya boleh tunai atau qris
        if metode_pembayaran not in ("tunai", "qris"):
            print("Metode pembayaran tidak valid!")
            return False
        # Jumlah uang harus angka bulat lebih dari 0
        if not isinstance(jumlah_bayar, int) or jumlah_bayar <= 0:
            print("Jumlah pembayaran tidak valid!")
            return False
        data = self.db.baca_data()
        # Cari pesanan sesuai ID
        pesanan = next((o for o in data["orders"] if o["id"] == order_id), None)
        if pesanan is None:
            print("Pesanan tidak ditemukan!")
            return False
        # Cek apakah metode bayar sama dengan yang dipilih pembeli
        metode_pesanan = pesanan.get("metode_pembayaran", "tunai")
        if metode_pembayaran != metode_pesanan:
            print("Metode pembayaran tidak sama dengan pilihan saat checkout!")
            return False
        # Pesanan harus berstatus selesai dulu sebelum dibayar
        if pesanan["status"] != "selesai":
            print("Pesanan belum selesai!")
            return False
        # Cegah pesanan dibayar dua kali
        if any(p["order_id"] == order_id and p["status_pembayaran"] == "berhasil"
                for p in data["payments"]):
            print("Pesanan sudah dibayar!")
            return False
        # Kalau tunai, uang bayar tidak boleh kurang dari total harga
        if metode_pembayaran == "tunai" and jumlah_bayar < pesanan["total_harga"]:
            print("Uang pembayaran belum mencukupi!")
            return False
        # Kalau QRIS, uang bayar harus pas sesuai total harga
        if metode_pembayaran == "qris" and jumlah_bayar != pesanan["total_harga"]:
            print("Nominal QRIS harus sesuai tagihan!")
            return False
        # Hitung uang kembalian
        kembalian = jumlah_bayar - pesanan["total_harga"]
        # Buat ID pembayaran baru
        payment_id = data["next_ids"]["payments"]
        data["next_ids"]["payments"] += 1
        # Catat pembayaran yang berhasil
        data["payments"].append({"id": payment_id, "order_id": order_id,
                                "metode_pembayaran": metode_pembayaran,
                                "jumlah_bayar": jumlah_bayar, "status_pembayaran": "berhasil"})
        # Kosongkan meja kalau pesanan sudah lunas
        self.db.sinkronkan_status_meja(data)
        # Simpan data ke database
        self.db.simpan_data(data)
        # Kembalikan ringkasan pembayaran
        hasil = {"total_tagihan": pesanan["total_harga"], "jumlah_bayar": jumlah_bayar,
                "kembalian": kembalian, "metode": metode_pembayaran}
        print("Pembayaran berhasil!")
        return hasil

    # Ambil daftar semua pembayaran yang sudah berhasil (khusus penjual)
    def ambil_laporan_pembayaran(self, pengguna):
        if pengguna is None or pengguna.role != "penjual":
            print("Akses ditolak!")
            return []
        data = self.db.baca_data()
        # Siapkan data pesanan dan user agar mudah dicari lewat ID
        orders = {o["id"]: o for o in data["orders"]}
        users = {u["id"]: u for u in data["users"]}
        rows = []
        # Gabungkan data pembayaran dengan nama pembeli dan tanggal pesanan
        for payment in data["payments"]:
            order = orders.get(payment["order_id"])
            user = users.get(order["user_id"]) if order else None
            if payment["status_pembayaran"] == "berhasil" and order and user:
                rows.append((payment["id"], payment["order_id"],
                            order.get("nama_pelanggan") or user["nama"],
                            payment["metode_pembayaran"], payment["jumlah_bayar"],
                            payment["status_pembayaran"], order["tanggal"], order["total_harga"]))
        # Urutkan dari transaksi paling baru
        return sorted(rows, reverse=True, key=lambda row: row[0])

    # Cek status bayar pesanan ("berhasil" atau "belum dibayar")
    def ambil_status_pembayaran(self, order_id):
        data = self.db.baca_data()
        payment = next((p for p in data["payments"]
                        if p["order_id"] == order_id and p["status_pembayaran"] == "berhasil"), None)
        return payment.get("status_pembayaran") if payment else "belum dibayar"

    # Hitung ringkasan penjualan untuk dashboard penjual
    def ambil_analitik(self, pengguna):
        if pengguna is None or pengguna.role != "penjual":
            return {}
        data = self.db.baca_data()
        orders = {o["id"]: o for o in data["orders"]}
        # Ambil semua pesanan yang sudah lunas
        paid_ids = {p["order_id"] for p in data["payments"]
                    if p["status_pembayaran"] == "berhasil"}
        paid_orders = [orders[oid] for oid in paid_ids if oid in orders]
        # Hitung pemasukan hari ini dan total pemasukan keseluruhan
        today = datetime.now().strftime("%Y-%m-%d")
        today_total = sum(o["total_harga"] for o in paid_orders if o["tanggal"].startswith(today))
        total = sum(o["total_harga"] for o in paid_orders)
        # Hitung jumlah terjual tiap menu untuk mencari menu paling laris
        details_count = {}
        menu_by_id = {m["id"]: m for m in data["menus"]}
        for detail in data["order_details"]:
            if detail["order_id"] in paid_ids and detail["menu_id"] in menu_by_id:
                item = menu_by_id[detail["menu_id"]]["nama_menu"]
                details_count[item] = details_count.get(item, 0) + detail["jumlah"]
        top_menu = max(details_count.items(), key=lambda x: x[1]) if details_count else ("Belum ada", 0)
        # Hitung jumlah pembayaran pakai tunai dan QRIS
        payments = [p for p in data["payments"] if p["status_pembayaran"] == "berhasil"]
        cash_count = sum(1 for p in payments if p["metode_pembayaran"] == "tunai")
        qris_count = sum(1 for p in payments if p["metode_pembayaran"] == "qris")
        return {
            "hari_ini": today_total,
            "total": total,
            "pesanan_selesai": len(paid_orders),
            "pesanan_aktif": sum(1 for o in data["orders"] if o["status"] in ("menunggu", "diproses")),
            "rata_rata": total // len(paid_orders) if paid_orders else 0,
            "menu_terlaris": top_menu[0],
            "jumlah_menu_terlaris": top_menu[1],
            "tunai": cash_count,
            "qris": qris_count,
        }

    # Simpan laporan penjualan ke file CSV
    def ekspor_laporan_csv(self, pengguna):
        if pengguna is None or pengguna.role != "penjual":
            return None
        rows = self.ambil_laporan_pembayaran(pengguna)
        # Simpan file CSV di folder yang sama dengan database
        folder = os.path.dirname(self.db.nama_database)
        path = os.path.join(folder, "laporan_penjualan.csv")
        # Tulis judul kolom dan isi laporan ke file CSV
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["ID Pembayaran", "ID Pesanan", "Pembeli", "Metode",
                            "Jumlah Bayar", "Status", "Tanggal", "Total Tagihan"])
            writer.writerows(rows)
        return path
