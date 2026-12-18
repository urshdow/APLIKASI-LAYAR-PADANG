import flet as ft
from services.menu_service import MenuService

# Keranjang pembeli: menampilkan menu pilihan, jumlah item, subtotal, dan tombol checkout.


MARUN = "#970909"
KREM = "#F8F5EF"
TEKS = "#2C2622"
REDUP = "#81766F"


# Bagian utama halaman keranjang.
def tampilkan_keranjang(page, pengguna, keranjang):
    menu_service = MenuService()
    menus = {item[0]: item for item in menu_service.ambil_semua_menu()}
    daftar_item = ft.Column(spacing=10)
    ringkasan_jumlah = ft.Text()
    subtotal_teks = ft.Text(size=20, weight=ft.FontWeight.BOLD, color="#27813A")
    tombol_lanjut = ft.Button(
        "Lanjut ke Checkout", icon=ft.Icons.ARROW_FORWARD,
        on_click=lambda e: page.navigate("/checkout"),
        style=ft.ButtonStyle(bgcolor=MARUN, color="#FFFFFF",
                            shape=ft.RoundedRectangleBorder(radius=10), padding=15)
    )

    def rupiah(n):
        return f"Rp {n:,}".replace(",", ".")

    # Menampilkan isi keranjang dan menghitung jumlah serta subtotal.
    def render(update=True):
        daftar_item.controls.clear()
        subtotal = 0
        jumlah_total = 0
        for mid, jumlah in list(keranjang.items()):
            item = menus.get(mid)
            if not item:
                continue
            _, nama, harga, _, _ = item
            subtotal += harga * jumlah
            jumlah_total += jumlah
            image_path = menu_service.ambil_gambar_menu(mid)
            image = ft.Image(src=image_path, width=82, height=72, fit=ft.BoxFit.COVER,
                            border_radius=10) if image_path else ft.Icon(ft.Icons.RESTAURANT)

            def change(delta, menu_id=mid):
                new_value = keranjang.get(menu_id, 0) + delta
                if new_value <= 0:
                    keranjang.pop(menu_id, None)
                elif new_value <= menu_service.ambil_stok_menu(menu_id):
                    keranjang[menu_id] = new_value
                render()

            daftar_item.controls.append(ft.Container(
                padding=12, border_radius=16, bgcolor="#FFFFFF",
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Row([
                    image,
                    ft.Column([
                        ft.Text(nama, size=15, color=TEKS, weight=ft.FontWeight.BOLD),
                        ft.Text(rupiah(harga), size=12, color=REDUP),
                        ft.Text(rupiah(harga * jumlah), size=13, color=HIJAU,
                                weight=ft.FontWeight.BOLD)
                    ], spacing=5, expand=True),
                    ft.Row([
                        ft.IconButton(ft.Icons.REMOVE_CIRCLE_OUTLINE,
                                    on_click=lambda e, menu_id=mid: change(-1, menu_id),
                                    icon_color=MARUN),
                        ft.Text(str(jumlah), size=14, weight=ft.FontWeight.BOLD),
                        ft.IconButton(ft.Icons.ADD_CIRCLE_OUTLINE,
                                    on_click=lambda e, menu_id=mid: change(1, menu_id),
                                    icon_color=MARUN)
                    ], spacing=0)
                ], spacing=10)
            ))
        if not daftar_item.controls:
            daftar_item.controls.append(ft.Container(
                padding=22, border_radius=10, bgcolor="#FFFFFF",
                content=ft.Text("Keranjang masih kosong. Pilih menu terlebih dahulu.", color=REDUP)
            ))
        ringkasan_jumlah.value = f"Jumlah item  {jumlah_total}"
        subtotal_teks.value = rupiah(subtotal)
        tombol_lanjut.disabled = not bool(keranjang)
        if update:
            page.update()

    render(update=False)
    # Menampilkan halaman keranjang, ringkasan, tombol kembali, dan tombol checkout.
    return ft.View(
        route="/keranjang", bgcolor=KREM,
        appbar=ft.AppBar(title=ft.Text("Halo, " + pengguna.nama, color=TEKS), bgcolor=KREM),
        controls=[ft.Column([
            ft.Row([
                ft.TextButton("‹ Kembali", on_click=lambda e: page.navigate("/pembeli")),
                ft.Container(expand=True),
                ft.Text("Keranjang Saya", size=20, weight=ft.FontWeight.BOLD, color=TEKS)
            ]),
            daftar_item,
            ft.Container(
                padding=18, border_radius=17, bgcolor="#FFFFFF",
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Column([
                    ft.Text("Ringkasan Pesanan", size=16, weight=ft.FontWeight.BOLD, color=TEKS),
                    ft.Row([ringkasan_jumlah, ft.Container(expand=True)]),
                    ft.Divider(height=1, color="#E8DED3"),
                    ft.Row([ft.Text("Subtotal", color=REDUP), ft.Container(expand=True), subtotal_teks]),
                    tombol_lanjut
                ], spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
            )
        ], spacing=12, scroll=ft.ScrollMode.AUTO, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)]
    )


HIJAU = "#27813A"
