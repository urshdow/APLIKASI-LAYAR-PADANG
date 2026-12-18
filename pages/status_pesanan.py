import flet as ft
from services.order_service import OrderService
from services.payment_service import PaymentService

# Halaman pembeli untuk melihat pesanan, tahap pengerjaan, dan total pembayaran.


MARUN = "#970909"
HIJAU = "#27813A"
KREM = "#F8F5EF"
TEKS = "#2C2622"
REDUP = "#81766F"


# Bagian utama halaman status pesanan.
def tampilkan_status_pesanan(page, pengguna):
    order_service = OrderService()
    payment_service = PaymentService()
    daftar_pesanan = ft.Column(spacing=10)

    def rupiah(angka):
        return f"Rp {angka:,}".replace(",", ".")

    # Membuat satu penanda tahap: diterima, diproses, atau selesai.
    def titik(label, aktif, selesai):
        warna = HIJAU if selesai else MARUN if aktif else "#E4E1DE"
        warna_teks = HIJAU if selesai else MARUN if aktif else REDUP
        return ft.Column([
            ft.Container(width=17, height=17, border_radius=10, bgcolor=warna),
            ft.Text(label, size=10, color=warna_teks, text_align=ft.TextAlign.CENTER)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4, expand=True)

    # Memuat pesanan dan membuat kartu berisi detail, status, dan total pembayaran.
    def perbarui_pesanan(e=None, update=True):
        daftar_pesanan.controls.clear()
        rows = order_service.ambil_pesanan_pembeli(pengguna)
        if not rows:
            daftar_pesanan.controls.append(ft.Container(
                padding=24, border_radius=10, bgcolor="#FFFFFF",
                content=ft.Text("Belum ada pesanan. Pesananmu akan muncul di sini.", color=REDUP)
            ))
        for order_id, nomor_meja, tanggal, total, status in rows:
            detail = order_service.ambil_detail_pesanan_pembeli(pengguna, order_id)
            ringkasan = ", ".join(f"{nama} ×{jumlah}" for nama, jumlah, _ in detail)
            metode = order_service.ambil_metode_pembayaran(order_id) or "tunai"
            pembayaran = payment_service.ambil_status_pembayaran(order_id)
            stage = {"menunggu": 0, "diproses": 1, "selesai": 2}.get(status, 0)
            status_selesai = status == "selesai"
            warna_badge = "#DDF7E5" if status_selesai else "#F5E6E5"
            warna_teks = HIJAU if status_selesai else MARUN
            try:
                tanggal_singkat = tanggal[5:16]
            except (TypeError, IndexError):
                tanggal_singkat = str(tanggal)
            card_controls = [
                    ft.Row([
                        ft.Text(f"ORD-{order_id:06d}", size=13,
                                weight=ft.FontWeight.BOLD, color=TEKS),
                        ft.Container(expand=True),
                        ft.Container(padding=ft.Padding.symmetric(horizontal=10, vertical=5),
                                    border_radius=10, bgcolor=warna_badge,
                                    content=ft.Text("Pesanan Selesai" if status_selesai else "Masuk",
                                                    size=11, color=warna_teks,
                                                    weight=ft.FontWeight.BOLD))
                    ]),
                    ft.Row([
                        ft.Text("Layar Padang", size=12, color=TEKS),
                        ft.Container(expand=True),
                        ft.Text(f"{metode.upper()} · {tanggal_singkat}", size=10, color=REDUP)
                    ]),
                    ft.Text(ringkasan or f"Meja {nomor_meja}", size=12, color=REDUP,
                            max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Row([
                        titik("Diterima", stage >= 0, status_selesai),
                        ft.Container(height=2, bgcolor=HIJAU if stage >= 1 else "#E4E1DE", expand=True),
                        titik("Diproses", stage >= 1, status_selesai),
                        ft.Container(height=2, bgcolor=HIJAU if stage >= 2 else "#E4E1DE", expand=True),
                        titik("Selesai", stage >= 2, status_selesai)
                    ], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.Divider(height=1, color="#E8DED3"),
                    ft.Row([
                        ft.Text("Pembayaran", size=12, color=REDUP),
                        ft.Container(expand=True),
                        ft.Text(rupiah(total), size=15, color=MARUN,
                                weight=ft.FontWeight.BOLD)
                    ]),
                    ft.Text("Sudah dibayar" if pembayaran == "berhasil" else
                            ("Menunggu pembayaran di kasir" if status_selesai else "Bayar setelah pesanan selesai"),
                            size=10, color=HIJAU if pembayaran == "berhasil" else REDUP)
                ]
            if metode == "qris" and pembayaran != "berhasil":
                card_controls.extend([
                    ft.Divider(height=1, color="#E8DED3"),
                    ft.Text("Pindai QRIS untuk membayar", size=12,
                            weight=ft.FontWeight.BOLD, color=TEKS),
                    ft.Image(src="qris.jpeg", width=190, height=220,
                            fit=ft.BoxFit.CONTAIN)
                ])
            daftar_pesanan.controls.append(ft.Container(
                padding=15, border_radius=10, bgcolor="#FFFFFF",
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Column(card_controls, spacing=10)
            ))
        if update:
            page.update()

    perbarui_pesanan(update=False)
    # Membuat halaman status pesanan dengan tombol kembali dan perbarui.
    return ft.View(
        route="/status-pesanan", bgcolor=KREM,
        appbar=ft.AppBar(
            title=ft.Text("Halo, " + pengguna.nama, color=TEKS), bgcolor=KREM,
            actions=[ft.IconButton(ft.Icons.REFRESH, tooltip="Perbarui",
                                    on_click=perbarui_pesanan)]
        ),
        controls=[ft.Column([
            ft.Row([
                ft.TextButton("‹ Kembali", on_click=lambda e: page.navigate("/pembeli")),
                ft.Container(expand=True),
                ft.Text("Status Pesanan", size=20, weight=ft.FontWeight.BOLD, color=TEKS),
                ft.Container(expand=True),
                ft.IconButton(ft.Icons.REFRESH, on_click=perbarui_pesanan)
            ]),
            daftar_pesanan
        ], spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)]
    )
