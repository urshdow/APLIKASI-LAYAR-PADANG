import flet as ft
from services.payment_service import PaymentService

# Halaman laporan penjualan: menampilkan ringkasan dan menyediakan ekspor CSV.


MARUN = "#970909"
KREM = "#F8F5EF"
HIJAU = "#27813A"
TEKS = "#2C2622"
REDUP = "#81766F"


def tampilkan_laporan_penjualan(page, pengguna):
    service = PaymentService()
    # Mengambil angka ringkasan untuk ditampilkan pada laporan.
    analitik = service.ambil_analitik(pengguna)
    pesan = ft.Text(size=12, color=HIJAU)

    # Mengubah angka menjadi tulisan berformat rupiah.
    def rupiah(angka):
        return f"Rp {angka:,}".replace(",", ".")

    # Menyimpan laporan penjualan ke file CSV.
    def ekspor(e):
        path = service.ekspor_laporan_csv(pengguna)
        pesan.value = f"Laporan tersimpan: {path}" if path else "Ekspor gagal."
        page.update()

    # Membuat kartu ringkasan seperti total penjualan dan jumlah pesanan.
    def kartu_ringkas(judul, nilai, keterangan, warna=MARUN):
        return ft.Container(
            expand=True, padding=14, border_radius=10, bgcolor="#FFFFFF",
            border=ft.Border.all(3, "#E8DED3"),
            content=ft.Column([
                ft.Text(judul, size=11, color=REDUP),
                ft.Text(nilai, size=19, color=warna, weight=ft.FontWeight.BOLD),
                ft.Text(keterangan, size=10, color=REDUP)
            ], spacing=5)
        )

    # Menyusun kartu ringkasan penjualan dan tombol ekspor laporan.
    return ft.View(
        route="/laporan-penjualan", bgcolor=KREM,
        appbar=ft.AppBar(title=ft.Text("Toko: Layar Padang", color=TEKS), bgcolor=KREM,
                        actions=[ft.IconButton(ft.Icons.HOME_OUTLINED, tooltip="Beranda penjual",
                                                on_click=lambda e: page.navigate("/penjual"))]),
        controls=[ft.Column([
            ft.Row([
                ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda e: page.navigate("/penjual")),
                ft.Text("Keuangan & Analisis", size=18, weight=ft.FontWeight.BOLD, color=TEKS),
                ft.Container(expand=True),
                ft.IconButton(ft.Icons.REFRESH, on_click=lambda e: page.navigate("/laporan-penjualan"))
            ]),
            ft.Row([
                kartu_ringkas("Pendapatan Hari Ini", rupiah(analitik.get("hari_ini", 0)),
                            f"{analitik.get('pesanan_selesai', 0)} order selesai"),
                kartu_ringkas("Total Pendapatan", rupiah(analitik.get("total", 0)),
                            f"{analitik.get('pesanan_selesai', 0)} selesai · {analitik.get('pesanan_aktif', 0)} aktif",
                            HIJAU)
            ], spacing=10),
            ft.Container(
                padding=15, border_radius=10, bgcolor="#FFFFFF",
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Column([
                    ft.Row([
                        ft.Text("Analisis Penjualan", size=16, weight=ft.FontWeight.BOLD, color=TEKS),
                        ft.Container(expand=True),
                        ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                    border_radius=10, bgcolor="#DDF7E5",
                                    content=ft.Text("Data JSON", size=10, color=HIJAU))
                    ]),
                    ft.Divider(height=1, color="#E8DED3"),
                    ft.Row([ft.Text("Menu Terlaris", size=12, color=REDUP), ft.Container(expand=True),
                            ft.Text(f"{analitik.get('menu_terlaris', 'Belum ada')} ({analitik.get('jumlah_menu_terlaris', 0)}x)",
                                    size=12, color=HIJAU, weight=ft.FontWeight.BOLD)]),
                    ft.Row([ft.Text("Rata-rata Order", size=12, color=REDUP), ft.Container(expand=True),
                            ft.Text(rupiah(analitik.get("rata_rata", 0)), size=12, color=MARUN,
                                    weight=ft.FontWeight.BOLD)]),
                    ft.Divider(height=1, color="#E8DED3"),
                    ft.Row([ft.Text("Pembayaran Tunai", size=12, color=REDUP), ft.Container(expand=True),
                            ft.Text(f"{analitik.get('tunai', 0)} transaksi", size=12, color=TEKS)]),
                    ft.Row([ft.Text("Pembayaran QRIS", size=12, color=REDUP), ft.Container(expand=True),
                            ft.Text(f"{analitik.get('qris', 0)} transaksi", size=12, color=TEKS)])
                ], spacing=10)
            ),
            ft.Button("Ekspor Laporan Penjualan (.csv)", icon=ft.Icons.DOWNLOAD,
                    on_click=ekspor,
                    style=ft.ButtonStyle(bgcolor="#690000", color="#FFFFFF",
                                            shape=ft.RoundedRectangleBorder(radius=10), padding=15)),
            pesan,
            ft.Text("Riwayat Transaksi", size=17, color=TEKS, weight=ft.FontWeight.BOLD),
        ], spacing=12, scroll=ft.ScrollMode.AUTO, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)]
    )
