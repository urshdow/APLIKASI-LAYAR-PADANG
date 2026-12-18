import flet as ft
from services.menu_service import MenuService

# Halaman pembeli untuk mencari menu, memilih kategori, mengatur jumlah, dan membuka keranjang.


MARUN = "#970909"
KREM = "#F8F5EF"
TEKS = "#2C2622"
REDUP = "#81766F"


def tampilkan_beranda_user(page, pengguna, keranjang, logout):
    menu_service = MenuService()
    semua_menu = menu_service.ambil_semua_menu()
    kategori_aktif = {"nilai": "Semua"}
    daftar_kartu = ft.Column(spacing=5)

    kategori = ["Semua"] + sorted({str(item[4]).strip() for item in semua_menu if item[4]})

    # Memperbarui jumlah item yang tampil pada tombol keranjang.
    def perbarui_keranjang():
        tombol_keranjang.content = (f"Lihat Keranjang  ·  {sum(keranjang.values())} item")
        page.update()

    def pilih_kategori(value):
        kategori_aktif["nilai"] = value
        render_menu()

    # Mencari menu sesuai teks pencarian dan kategori yang dipilih.
    def render_menu(e=None, update=True):
        daftar_kartu.controls.clear()
        query = (pencarian.value or "").strip().lower()
        hasil = [item for item in semua_menu
                if (kategori_aktif["nilai"] == "Semua" or item[4] == kategori_aktif["nilai"])
                and query in (str(item[1]) + " " + str(item[3] or "") + " " + str(item[4] or "")).lower()]

        if not hasil:
            daftar_kartu.controls.append(ft.Container(
                padding=20, border_radius=16, bgcolor="#FFFFFF",
                content=ft.Text("Menu tidak ditemukan.", color=REDUP)))

        for item in hasil:
            menu_id, nama, harga, deskripsi, kat = item
            jumlah = keranjang.get(menu_id, 0)
            stok = menu_service.ambil_stok_menu(menu_id)
            gambar_path = menu_service.ambil_gambar_menu(menu_id)
            gambar_kontrol = (
                ft.Image(src=gambar_path, width=65, height=65,
                        fit=ft.BoxFit.COVER, border_radius=10)
                if gambar_path else
                ft.Icon(ft.Icons.RESTAURANT, color=MARUN, size=26)
            )
            gambar = ft.Container(
                width=65, height=65, border_radius=10, bgcolor="#F2E9DF",
                alignment=ft.Alignment.CENTER,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                content=gambar_kontrol
            )

            # Tombol tambah/kurangi jumlah; jumlah tidak boleh melebihi stok.
            def ubah_jumlah(delta, id_menu=menu_id):
                nilai = keranjang.get(id_menu, 0) + delta
                batas = menu_service.ambil_stok_menu(id_menu)
                if delta > 0 and nilai > batas:
                    return
                if nilai > 0:
                    keranjang[id_menu] = nilai
                else:
                    keranjang.pop(id_menu, None)
                render_menu()
                perbarui_keranjang()

            # Kartu menampilkan gambar, kategori, stok, nama, harga, dan tombol jumlah.
            daftar_kartu.controls.append(ft.Container(
                padding=5, border=ft.Border.all(3, "#E8DED3"),
                border_radius=10, bgcolor="#FFFFFF",
                content=ft.Row([
                    gambar,
                    ft.Column([
                        ft.Row([
                            ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                        border_radius=8, bgcolor="#F2EEE8",
                                        content=ft.Text(kat or "Menu", size=11, color=REDUP)),
                            ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                        border_radius=8, bgcolor="#DDF7E5",
                                        content=ft.Text(f"Stok: {stok}", size=11, color="#27813A")),
                        ]),
                        ft.Text(nama, size=16, weight=ft.FontWeight.BOLD, color=TEKS),
                        ft.Text(f"Rp {harga:,}".replace(",", "."), size=14,
                                color=MARUN, weight=ft.FontWeight.BOLD),
                    ], spacing=4, expand=True),
                    ft.Row([
                        ft.IconButton(ft.Icons.REMOVE_CIRCLE_OUTLINE,
                                    icon_color=MARUN, icon_size=24,
                                    on_click=lambda e, mid=menu_id: ubah_jumlah(-1, mid)),
                        ft.Text(str(jumlah), size=14, weight=ft.FontWeight.BOLD,
                                width=18, text_align=ft.TextAlign.CENTER),
                        ft.IconButton(ft.Icons.ADD_CIRCLE_OUTLINE, icon_color=MARUN,
                                    icon_size=24,
                                    on_click=lambda e, mid=menu_id: ubah_jumlah(1, mid)),
                    ], spacing=0, vertical_alignment=ft.CrossAxisAlignment.CENTER)
                ], spacing=11, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            ))
        if update:
            page.update()

    # Kotak pencarian; daftar menu diperbarui saat teks berubah.
    pencarian = ft.TextField(
        hint_text="Cari menu makanan...", prefix_icon=ft.Icons.SEARCH,
        border_radius=10, bgcolor="#FFFFFF", border_color="#E8DED3",
        on_change=render_menu
    )

    chips = ft.Row(spacing=8, scroll=ft.ScrollMode.AUTO)

    # Membuat tombol kategori dan menandai kategori yang dipilih.
    def render_kategori():
        chips.controls.clear()
        for kat in kategori:
            aktif = kategori_aktif["nilai"] == kat
            chips.controls.append(ft.Button(
                kat, on_click=lambda e, val=kat: pilih_kategori(val),
                style=ft.ButtonStyle(
                    bgcolor=MARUN if aktif else "#FFFFFF",
                    color="#FFFFFF" if aktif else TEKS,
                    side=ft.BorderSide(1, MARUN if aktif else "#E8DED3"),
                    shape=ft.RoundedRectangleBorder(radius=10), padding=ft.Padding.symmetric(horizontal=17, vertical=10)
                )
            ))

    def pilih_kategori(value):
        kategori_aktif["nilai"] = value
        render_kategori()
        render_menu()

    tombol_keranjang = ft.FloatingActionButton(content="Lihat Keranjang  ·  " + str(sum(keranjang.values())) + " item", 
        icon=ft.Icons.SHOPPING_BAG_OUTLINED,
        bgcolor=MARUN,
        foreground_color="#FFFFFF",
        shape=ft.RoundedRectangleBorder(radius=10),
        on_click=lambda e: page.navigate("kernnanjag"),
    )

    render_kategori()
    render_menu(update=False)

    # Tombol untuk membuka keranjang dan melihat jumlah item pilihan.
    tombol_keranjang = ft.FloatingActionButton(
        content="Lihat Keranjang  ·  " + str(sum(keranjang.values())) + " item",
        icon=ft.Icons.SHOPPING_BAG_OUTLINED,
        bgcolor=MARUN,
        foreground_color="#FFFFFF",
        shape=ft.RoundedRectangleBorder(radius=10),
        on_click=lambda e: page.navigate("/keranjang"),
    )

    render_kategori()
    render_menu(update=False)

    # Menyusun halaman pembeli, termasuk tombol riwayat, keluar, pencarian, kategori, dan daftar menu.
    return ft.View(
        route="/pembeli",
        floating_action_button=tombol_keranjang,
        floating_action_button_location=ft.FloatingActionButtonLocation.CENTER_FLOAT,
        appbar=ft.AppBar(
            title=ft.Text("Layar Padang", color=TEKS),
            bgcolor=KREM,
            actions=[
                ft.IconButton(
                    ft.Icons.RECEIPT_LONG,
                    tooltip="Riwayat pesanan",
                    on_click=lambda e: page.navigate("/status-pesanan"),
                ),
                ft.IconButton(
                    ft.Icons.LOGOUT,
                    tooltip="Keluar",
                    on_click=logout,
                ),
            ],
        ),
        bgcolor=KREM,
        controls=[
            ft.Column(
                [
                    ft.Container(
                        padding=15,
                        border=ft.Border.all(3, "#E8DED3"),
                        border_radius=10,
                        bgcolor="#FFFFFF",
                        content=ft.Row(
                            [
                                ft.Container(
                                    width=56,
                                    height=56,
                                    border_radius=10,
                                    bgcolor=MARUN,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Icon(
                                        ft.Icons.STORE,
                                        color="#FFFFFF",
                                        size=30,
                                    ),
                                ),
                                ft.Column(
                                    [
                                        ft.Text(
                                            "Layar Padang",
                                            size=16,
                                            weight=ft.FontWeight.BOLD,
                                            color=TEKS,
                                        ),
                                        ft.Row(
                                            [
                                                ft.Text(
                                                    "Masakan Padang",
                                                    size=12,
                                                    color=REDUP,
                                                ),
                                                ft.Text("•", color=REDUP),
                                                ft.Icon(
                                                    ft.Icons.STAR,
                                                    color="#E3A800",
                                                    size=15,
                                                ),
                                                ft.Text(
                                                    "4.8",
                                                    size=12,
                                                    color="#18863B",
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                            ],
                                            spacing=5,
                                        ),
                                    ],
                                    spacing=5,
                                    expand=True,
                                ),
                            ],
                            spacing=12,
                        ),
                    ),
                    pencarian,
                    chips,
                    ft.Text(
                        "Daftar Menu",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color=TEKS, 
                    ),
                    daftar_kartu,
                    ft.Container(height=4),
                ],
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            )
        ],
    )
