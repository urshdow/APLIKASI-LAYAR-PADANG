import json
import os


class Database:
    """Penyimpanan sederhana berbasis satu file JSON."""

    def __init__(self):
        folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")           # Tentukan folder database di dalam folder utama proyek.
        os.makedirs(folder, exist_ok=True)                                                      # Buat folder jika belum ada; lanjut tanpa error jika sudah ada.
        self.nama_database = os.path.join(folder, "pos_padang.json")                            # Simpan alamat file JSON database.

    def baca_data(self):
        if not os.path.exists(self.nama_database):                                              # Jika file belum ada, gunakan data awal di bawah ini.
            return {
                "users": [], "menus": [],                                                       # Daftar pengguna dan menu dimulai dalam keadaan kosong.
                "tables": [
                    {"id": nomor, "nomor_meja": nomor, "status": "kosong"}
                    for nomor in range(1, 11)
                ],                                                                              # Siapkan 10 meja dengan status awal "kosong".
                "orders": [], "order_details": [], "payments": [],                              # Data pesanan dan pembayaran dimulai kosong.
                "next_ids": {"users": 1, "menus": 1, "orders": 1,
                            "order_details": 1, "payments": 1}                                  # Angka ini adalah ID berikutnya untuk setiap jenis data.
            }
        with open(self.nama_database, "r", encoding="utf-8") as file:                           # Buka file database untuk dibaca.
            return json.load(file)                                                              # Ubah isi JSON menjadi data Python.

    def simpan_data(self, data):
        sementara = self.nama_database + ".tmp"                                                 # Gunakan file sementara saat menulis data baru.
        with open(sementara, "w", encoding="utf-8") as file:                                    # Buka file sementara untuk ditulis.
            json.dump(data, file, ensure_ascii=False, indent=2)                                 # Simpan JSON dengan format rapi dan huruf tetap terbaca.
        os.replace(sementara, self.nama_database)                                               # Ganti file database dengan file baru yang sudah selesai ditulis.

    @staticmethod
    def sinkronkan_status_meja(data):
        meja_aktif = {
            pesanan.get("table_id")
            for pesanan in data["orders"]
            if pesanan.get("status") in ("menunggu", "diproses")
            and pesanan.get("table_id") is not None
        }  # Catat ID meja yang punya pesanan berstatus "menunggu" atau "diproses".
        berubah = False
        for meja in data["tables"]:
            status = "terisi" if meja["id"] in meja_aktif else "kosong"                         # Meja dengan pesanan aktif berarti sedang terisi.
            if meja.get("status") != status:
                meja["status"] = status                                                         # Perbarui status meja jika berbeda dari status yang seharusnya.
                berubah = True                                                                  # Tandai bahwa setidaknya satu meja sudah berubah.
        return berubah                                                                          # Beri tahu pemanggil apakah ada status yang berubah.

    def buat_tabel(self):
        if not os.path.exists(self.nama_database):                                              # Buat file hanya jika belum tersedia.
            self.simpan_data(self.baca_data())                                                  # Simpan struktur data awal ke file.

    def isi_data_meja(self):
        data = self.baca_data()                                                                 # Baca data yang tersimpan saat ini.
        nomor_ada = {meja["nomor_meja"] for meja in data["tables"]}                             # Catat nomor meja yang sudah ada.
        for nomor in range(1, 11):                                                              # Periksa meja nomor 1 sampai 10.
            if nomor not in nomor_ada:
                data["tables"].append({"id": nomor, "nomor_meja": nomor, "status": "kosong"})   # Tambahkan meja yang belum tercatat.
        self.simpan_data(data)                                                                  # Simpan data setelah semua meja tersedia.


db = Database()                                                                                 # Buat objek database yang bisa dipakai modul lain.

if __name__ == "__main__":
    db.buat_tabel()                                     # Buat file awal jika database.py dijalankan langsung.
    db.isi_data_meja()                                  # Pastikan 10 meja tersedia.
    print("Data JSON siap digunakan:", db.nama_database)
