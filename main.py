
import flet as ft

from pages.login import tampilkan_login
from pages.register import tampilkan_register
from pages.beranda_user import tampilkan_beranda_user
from pages.beranda_penjual import tampilkan_beranda_penjual
from pages.keranjang import tampilkan_keranjang
from pages.checkout import tampilkan_checkout
from pages.status_pesanan import tampilkan_status_pesanan
from pages.pesanan_masuk import tampilkan_pesanan_masuk
from pages.pembayaran import tampilkan_pembayaran
from pages.kasir_cepat import tampilkan_kasir_cepat
from pages.laporan_penjualan import tampilkan_laporan_penjualan
from pages.kelola_menu import tampilkan_kelola_menu


def main(page: ft.Page):

    page.title = "Layar Padang"

    # =========================
    # TEMA APLIKASI
    # =========================

    page.theme_mode = ft.ThemeMode.LIGHT
    page.fonts = {
        "Manrope": "fonts/Manrope.ttf"
    }

    page.theme = ft.Theme(
        color_scheme_seed="#8B2525",
        scaffold_bgcolor="#F7F1E7",
        card_bgcolor="#FFFFFF",
        font_family="Manrope",
        use_material3=True
    )

    page.bgcolor = "#F7F1E7"
    page.padding = 18

    # =========================
    # UKURAN JENDELA DESKTOP
    # =========================

    if not page.platform.is_mobile():

        page.window.width = 440
        page.window.height = 820

        page.window.min_width = 360
        page.window.min_height = 640

        page.window.resizable = True
        page.run_task(page.window.center)

    # Menyimpan data sesi pengguna
    sesi = {
        "pengguna": None,
        "keranjang": {}
    }

    # Setelah login berhasil
    # FITUR FOTO 1: setelah login, arahkan pembeli atau penjual ke berandanya.
    def setelah_login(pengguna):

        sesi["pengguna"] = pengguna

        if pengguna.role == "pembeli":
            page.navigate("/pembeli")

        elif pengguna.role == "penjual":
            page.navigate("/penjual")

    # Logout
    def logout(e):

        sesi["pengguna"] = None
        sesi["keranjang"] = {}

        page.navigate("/login")

    # Mengatur navigasi halaman
    def route_change(e):

        halaman = page.route

        page.views.clear()

        # FOTO 1: rute login dan tautan ke registrasi.
        # LOGIN
        if halaman in ("/", "/login"):

            page.views.append(
                tampilkan_login(
                    page,
                    setelah_login,
                    lambda: page.navigate("/register")
                )
            )

        # FOTO 2: rute pendaftaran akun.
        # REGISTER
        elif halaman == "/register":

            page.views.append(
                tampilkan_register(page)
            )

        # FOTO 3: rute beranda dengan menu, pencarian, kategori, dan keranjang.
        # BERANDA PEMBELI
        elif halaman == "/pembeli":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_beranda_user(
                    page,
                    pengguna,
                    sesi["keranjang"],
                    logout
                )
            )

        # FOTO 4: rute keranjang pembeli.
        # KERANJANG
        elif halaman == "/keranjang":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_keranjang(
                    page,
                    pengguna,
                    sesi["keranjang"]
                )
            )

        # FOTO 5: rute checkout dan pembayaran pembeli.
        # CHECKOUT
        elif halaman == "/checkout":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_checkout(
                    page,
                    pengguna,
                    sesi["keranjang"]
                )
            )

        # FOTO 6: rute status dan riwayat pesanan pembeli.
        # STATUS PESANAN
        elif halaman == "/status-pesanan":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_status_pesanan(
                    page,
                    pengguna
                )
            )

        # DASHBOARD PENJUAL
        elif halaman == "/penjual":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_beranda_penjual(
                    page,
                    pengguna,
                    logout
                )
            )

        # KELOLA MENU
        elif halaman == "/kelola-menu":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_kelola_menu(
                    page,
                    pengguna
                )
            )

        # PESANAN MASUK
        elif halaman == "/pesanan-masuk":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_pesanan_masuk(
                    page,
                    pengguna
                )
            )

        # PEMBAYARAN
        elif halaman == "/pembayaran":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_pembayaran(
                    page,
                    pengguna
                )
            )

        # KASIR CEPAT
        elif halaman == "/kasir":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            page.views.append(tampilkan_kasir_cepat(page, pengguna))

        # LAPORAN PENJUALAN
        elif halaman == "/laporan-penjualan":

            pengguna = sesi["pengguna"]

            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            page.views.append(
                tampilkan_laporan_penjualan(
                    page,
                    pengguna
                )
            )

        # Tengahkan isi setiap halaman, bukan hanya posisi jendela desktop.
        for view in page.views:
            view.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        page.update()

    # Mengaktifkan navigasi
    page.on_route_change = route_change

    page.navigate("/login")


if __name__ == "__main__":
    ft.run(main)
