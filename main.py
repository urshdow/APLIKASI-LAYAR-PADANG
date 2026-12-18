# Ambil library Flet untuk bikin tampilan aplikasi
import flet as ft

# Ambil halaman login dan daftar akun
from pages.login import tampilkan_login
from pages.register import tampilkan_register
# Ambil halaman-halaman untuk pembeli
from pages.beranda_user import tampilkan_beranda_user
from pages.beranda_penjual import tampilkan_beranda_penjual
from pages.keranjang import tampilkan_keranjang
from pages.checkout import tampilkan_checkout
from pages.status_pesanan import tampilkan_status_pesanan
# Ambil halaman-halaman untuk penjual
from pages.pesanan_masuk import tampilkan_pesanan_masuk
from pages.pembayaran import tampilkan_pembayaran
from pages.kasir_cepat import tampilkan_kasir_cepat
from pages.laporan_penjualan import tampilkan_laporan_penjualan
from pages.kelola_menu import tampilkan_kelola_menu


# Fungsi utama untuk menjalankan aplikasi
def main(page: ft.Page):

    # Judul jendela aplikasi
    page.title = "Layar Padang"

    # =========================
    # TEMA APLIKASI
    # =========================

    # Pakai tema terang
    page.theme_mode = ft.ThemeMode.LIGHT
    # Pakai font Manrope
    page.fonts = {
        "Manrope": "fonts/Manrope.ttf"
    }

    # Atur warna utama, warna latar, dan gaya tampilan aplikasi
    page.theme = ft.Theme(
        color_scheme_seed="#8B2525",
        scaffold_bgcolor="#F7F1E7",
        card_bgcolor="#FFFFFF",
        font_family="Manrope",
        use_material3=True
    )

    # Warna latar halaman dan jarak tepi
    page.bgcolor = "#F7F1E7"
    page.padding = 18

    # =========================
    # UKURAN JENDELA DESKTOP
    # =========================

    # Kalau dibuka di komputer, atur ukuran jendela seperti layar HP
    if not page.platform.is_mobile():

        page.window.width = 440
        page.window.height = 820

        # Batas ukuran terkecil jendela
        page.window.min_width = 360
        page.window.min_height = 640

        # Jendela bisa diubah ukurannya dan ditaruh di tengah layar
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

        # Simpan data user yang baru login
        sesi["pengguna"] = pengguna

        # Arahkan ke halaman sesuai peran (pembeli atau penjual)
        if pengguna.role == "pembeli":
            page.navigate("/pembeli")

        elif pengguna.role == "penjual":
            page.navigate("/penjual")

    # Logout
    def logout(e):

        # Hapus data user dan keranjang saat keluar
        sesi["pengguna"] = None
        sesi["keranjang"] = {}

        # Balik ke halaman login
        page.navigate("/login")

    # Mengatur navigasi halaman
    def route_change(e):

        # Cek alamat halaman yang sedang dibuka
        halaman = page.route

        # Hapus tampilan lama sebelum pindah halaman
        page.views.clear()

        # FOTO 1: rute login dan tautan ke registrasi.
        # LOGIN
        if halaman in ("/", "/login"):

            # Tampilkan halaman login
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

            # Tampilkan halaman daftar akun baru
            page.views.append(
                tampilkan_register(page)
            )

        # FOTO 3: rute beranda dengan menu, pencarian, kategori, dan keranjang.
        # BERANDA PEMBELI
        elif halaman == "/pembeli":

            pengguna = sesi["pengguna"]

            # Kalau belum login atau bukan pembeli, balikkan ke login
            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            # Tampilkan halaman utama pembeli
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

            # Pastikan hanya pembeli yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            # Tampilkan halaman keranjang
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

            # Pastikan hanya pembeli yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            # Tampilkan halaman checkout pesanan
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

            # Pastikan hanya pembeli yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "pembeli":
                page.navigate("/login")
                return

            # Tampilkan halaman cek status pesanan
            page.views.append(
                tampilkan_status_pesanan(
                    page,
                    pengguna
                )
            )

        # DASHBOARD PENJUAL
        elif halaman == "/penjual":

            pengguna = sesi["pengguna"]

            # Kalau belum login atau bukan penjual, balikkan ke login
            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            # Tampilkan halaman utama penjual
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

            # Pastikan hanya penjual yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            # Tampilkan halaman kelola menu
            page.views.append(
                tampilkan_kelola_menu(
                    page,
                    pengguna
                )
            )

        # PESANAN MASUK
        elif halaman == "/pesanan-masuk":

            pengguna = sesi["pengguna"]

            # Pastikan hanya penjual yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            # Tampilkan halaman daftar pesanan masuk
            page.views.append(
                tampilkan_pesanan_masuk(
                    page,
                    pengguna
                )
            )

        # PEMBAYARAN
        elif halaman == "/pembayaran":

            pengguna = sesi["pengguna"]

            # Pastikan hanya penjual yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            # Tampilkan halaman pembayaran
            page.views.append(
                tampilkan_pembayaran(
                    page,
                    pengguna
                )
            )

        # KASIR CEPAT
        elif halaman == "/kasir":

            pengguna = sesi["pengguna"]

            # Pastikan hanya penjual yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            # Tampilkan halaman kasir cepat
            page.views.append(tampilkan_kasir_cepat(page, pengguna))

        # LAPORAN PENJUALAN
        elif halaman == "/laporan-penjualan":

            pengguna = sesi["pengguna"]

            # Pastikan hanya penjual yang bisa buka halaman ini
            if pengguna is None or pengguna.role != "penjual":
                page.navigate("/login")
                return

            # Tampilkan halaman laporan penjualan
            page.views.append(
                tampilkan_laporan_penjualan(
                    page,
                    pengguna
                )
            )

        # Tengahkan isi setiap halaman, bukan hanya posisi jendela desktop.
        for view in page.views:
            view.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        # Perbarui layar aplikasi
        page.update()

    # Mengaktifkan navigasi
    page.on_route_change = route_change

    # Buka halaman login saat aplikasi pertama kali jalan
    page.navigate("/login")


# Jalankan aplikasi saat file ini dibuka langsung
if __name__ == "__main__":
    ft.run(main)
