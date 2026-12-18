import flet as ft
from services.menu_service import MenuService
from services.order_service import OrderService

# Halaman utama penjual, berisi ringkasan dan pintasan ke fitur penjual.


MARUN = "#970909"
KREM = "#F8F5EF"
TEKS = "#2C2622"
REDUP = "#81766F"


def tampilkan_beranda_penjual(page, pengguna, logout):
    order_service = OrderService()
    menu_service = MenuService()
    menu_id_by_name = {item[1]: item[0] for item in menu_service.ambil_semua_menu()}
    pesanan = order_service.ambil_semua_pesanan(pengguna)
    aktif = sum(1 for item in pesanan if item[5] in ("menunggu", "diproses"))

    # Membuat tombol yang membuka halaman pilihan.
    def pintasan(label, icon, route):
        return ft.Container(
            expand=True, on_click=lambda e: page.navigate(route),
            ink=True, padding=10, border_radius=10, bgcolor="#FFFFFF",
            border=ft.Border.all(3, "#E8DED3"),
            content=ft.Column([
                ft.Container(width=58, height=58, border_radius=10,
                            alignment=ft.Alignment.CENTER, bgcolor="#FFFDFC",
                            border=ft.Border.all(3, "#E8DED3"),
                            content=ft.Icon(icon, color=MARUN, size=27)),
                ft.Text(label, size=12, color=TEKS, text_align=ft.TextAlign.CENTER)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=7)
        )

    daftar_kartu = []
    for row in pesanan[:5]:
        order_id, nama, meja, tanggal, total, status = row
        detail = order_service.ambil_detail_pesanan(pengguna, order_id)
        menu_dipesan = []
        for nama_menu, jumlah, _ in detail:
            menu_id = menu_id_by_name.get(nama_menu)
            gambar_path = menu_service.ambil_gambar_menu(menu_id) if menu_id is not None else None
            isi_menu = []
            if gambar_path:
                isi_menu.append(ft.Image(
                    src=gambar_path, width=38, height=38,
                    fit=ft.BoxFit.COVER, border_radius=10
                ))
            isi_menu.append(ft.Text(
                f"{nama_menu} ×{jumlah}", size=11,
                color=MARUN, weight=ft.FontWeight.BOLD
            ))
            menu_dipesan.append(ft.Container(
                padding=5, border_radius=10, bgcolor="#FFF3E8",
                border=ft.Border.all(3, "#F0D9C5"),
                content=ft.Row(isi_menu, spacing=7, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            ))
        warna_status = "#DDF7E5" if status == "selesai" else "#FFF0D6"
        teks_status = "#21823A" if status == "selesai" else "#91600A"
        daftar_kartu.append(ft.Container(
            on_click=lambda e: page.navigate("/pesanan-masuk"),
            ink=True, padding=10, border_radius=10, bgcolor="#FFFFFF",
            border=ft.Border.all(3, "#E8DED3"),
            content=ft.Row([
                ft.Column([
                    ft.Row([
                        ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                    border_radius=10, bgcolor="#F2EEE8",
                                    content=ft.Text(f"ORD-{order_id:06d}", size=10, color=REDUP)),
                        ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                    border_radius=10, bgcolor=warna_status,
                                    content=ft.Text(f"Pesanan {status.title()}", size=10, color=teks_status))
                    ], spacing=5),
                    ft.Text(nama, size=14, weight=ft.FontWeight.BOLD, color=TEKS),
                    ft.Row(
                        menu_dipesan or [ft.Text("Detail menu tidak tersedia", size=11, color=REDUP)],
                        spacing=6, run_spacing=6, wrap=True
                    ),
                    ft.Text(f"Meja {meja} · {tanggal} · Rp{total:,}".replace(",", "."),
                            size=10, color=REDUP, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS)
                ], spacing=6, expand=True),
                ft.Icon(ft.Icons.CHEVRON_RIGHT, color=REDUP)
            ], spacing=10)
        ))

    if not daftar_kartu:
        daftar_kartu.append(ft.Container(
            padding=15, border_radius=10, bgcolor="#FFFFFF",
            border=ft.Border.all(3, "#E8DED3"),
            content=ft.Text("Belum ada pesanan masuk.", color=REDUP)
        ))

    # Menyusun beranda penjual, termasuk jumlah pesanan aktif dan pintasan fitur.
    return ft.View(
        route="/penjual",
        appbar=ft.AppBar(
            title=ft.Text("Toko: Layar Padang", color=TEKS),
            bgcolor=KREM,
            actions=[ft.IconButton(ft.Icons.LOGOUT, tooltip="Keluar", on_click=logout)]
        ),
        bgcolor=KREM,
        controls=[ft.Column([
            ft.Container(
                padding=14, bgcolor="#FFFFFF", border_radius=10,
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Row([
                    ft.Container(width=46, height=46, border_radius=10, bgcolor=MARUN,
                                alignment=ft.Alignment.CENTER,
                                content=ft.Icon(ft.Icons.STORE, color="#FFFFFF", size=23)),
                    ft.Column([
                        ft.Text("Layar Padang", size=15, weight=ft.FontWeight.BOLD, color=TEKS),
                        ft.Row([
                            ft.Text("Panel Penjual", size=11, color=REDUP),
                            ft.Text("•", color=REDUP),
                            ft.Text("TOKO BUKA", size=11, color="#21823A",
                                    weight=ft.FontWeight.BOLD)
                        ], spacing=5)
                    ], spacing=4, expand=True),
                    ft.Icon(ft.Icons.CHECK_CIRCLE, color="#59A766", size=27)
                ], spacing=10)
            ),
            ft.Row([
                pintasan("Pesanan", ft.Icons.SET_MEAL, "/pesanan-masuk"),
                pintasan("Menu", ft.Icons.MENU_BOOK, "/kelola-menu"),
                pintasan("Kasir", ft.Icons.POINT_OF_SALE, "/kasir"),
                pintasan("Keuangan", ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED,
                        "/laporan-penjualan")
            ], spacing=8),
            ft.Row([
                ft.Text("Pesanan Terbaru", size=17, weight=ft.FontWeight.BOLD, color=TEKS),
                ft.Container(expand=True),
                ft.Container(padding=ft.Padding.symmetric(horizontal=9, vertical=5),
                            border_radius=10, bgcolor="#F5E6E5",
                            content=ft.Text(f"{aktif} Aktif", size=11, color=MARUN)),
                ft.TextButton("Lihat Semua", on_click=lambda e: page.navigate("/pesanan-masuk"),
                            style=ft.ButtonStyle(color=MARUN))
            ], spacing=5),
            *daftar_kartu
        ], spacing=12, scroll=ft.ScrollMode.AUTO, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)]
    )
