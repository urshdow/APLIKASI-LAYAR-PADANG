import flet as ft
from services.menu_service import MenuService
from services.order_service import OrderService

# Checkout pembeli: melihat total, memilih metode bayar dan meja, lalu mengirim pesanan.


MARUN = "#970909"
HIJAU = "#27813A"
KREM = "#F8F5EF"
TEKS = "#2C2622"
REDUP = "#81766F"


# Bagian utama halaman checkout.
def tampilkan_checkout(page, pengguna, keranjang):
    menu_service = MenuService()
    order_service = OrderService()
    menus = {item[0]: item for item in menu_service.ambil_semua_menu()}
    meja_tersedia = order_service.ambil_meja_tersedia()
    metode = {"value": "tunai"}
    status = ft.Text(size=12, color=MARUN)
    daftar_item = ft.Column(spacing=6)
    total = sum(menus[mid][2] * qty for mid, qty in keranjang.items() if mid in menus)
    pilihan_meja = ft.Dropdown(
        label="Nomor meja",
        width=300,
        options=[ft.DropdownOption(key=str(m[0]), text=f"Meja {m[1]}") for m in meja_tersedia]
    )

    # Memuat ulang daftar nomor meja yang masih kosong.
    def perbarui_meja(e=None):
        tersedia = order_service.ambil_meja_tersedia()
        pilihan_meja.options = [
            ft.DropdownOption(key=str(m[0]), text=f"Meja {m[1]}")
            for m in tersedia
        ]
        if pilihan_meja.value and all(str(m[0]) != pilihan_meja.value for m in tersedia):
            pilihan_meja.value = None
        status.value = "Daftar meja diperbarui."
        page.update()

    for mid, qty in keranjang.items():
        item = menus.get(mid)
        if item:
            daftar_item.controls.append(ft.Row([
                ft.Text(f"{item[1]}  {qty} × {item[2]:,}".replace(",", "."),
                        size=12, color=TEKS),
                ft.Container(expand=True),
                ft.Text(f"Rp {item[2] * qty:,}".replace(",", "."),
                        size=12, weight=ft.FontWeight.BOLD, color=TEKS)
            ]))

    def rupiah(n):
        return f"Rp {n:,}".replace(",", ".")

    # Panel QRIS muncul jika pembeli memilih pembayaran dengan QRIS.
    qris_panel = ft.Container(
        visible=False, padding=16, border_radius=16, bgcolor="#FFFFFF",
        border=ft.Border.all(1, "#E8DED3"),
        content=ft.Column([
            ft.Text("Pembayaran QRIS", size=15, weight=ft.FontWeight.BOLD, color=TEKS),
            ft.Image(src="qris.jpeg", width=300, height=360, fit=ft.BoxFit.CONTAIN),
            ft.Text("Pindai kode dengan aplikasi pembayaran", size=11, color=REDUP),
            ft.Text(rupiah(total), size=23, weight=ft.FontWeight.BOLD, color=MARUN)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8)
    )

    indikator_tunai = ft.Icon(ft.Icons.RADIO_BUTTON_CHECKED, color=MARUN)
    indikator_qris = ft.Icon(ft.Icons.RADIO_BUTTON_UNCHECKED, color=REDUP)

    # Menyimpan pilihan tunai atau QRIS dan memperbarui tampilannya.
    def pilih_metode(nama):
        metode["value"] = nama
        kartu_tunai.border = ft.Border.all(2, MARUN if nama == "tunai" else "#E8DED3")
        kartu_tunai.bgcolor = "#F6E8E6" if nama == "tunai" else "#FFFFFF"
        kartu_qris.border = ft.Border.all(2, MARUN if nama == "qris" else "#E8DED3")
        kartu_qris.bgcolor = "#F6E8E6" if nama == "qris" else "#FFFFFF"
        indikator_tunai.icon = (
            ft.Icons.RADIO_BUTTON_CHECKED if nama == "tunai"
            else ft.Icons.RADIO_BUTTON_UNCHECKED
        )
        indikator_tunai.color = MARUN if nama == "tunai" else REDUP
        indikator_qris.icon = (
            ft.Icons.RADIO_BUTTON_CHECKED if nama == "qris"
            else ft.Icons.RADIO_BUTTON_UNCHECKED
        )
        indikator_qris.color = MARUN if nama == "qris" else REDUP
        qris_panel.visible = nama == "qris"
        page.update()

    kartu_tunai = ft.Container(
        on_click=lambda e: pilih_metode("tunai"), padding=13,
        border=ft.Border.all(2, MARUN), border_radius=14, bgcolor="#F6E8E6",
        content=ft.Row([
            ft.Icon(ft.Icons.PAYMENTS_OUTLINED, color=MARUN),
            ft.Column([ft.Text("Tunai", weight=ft.FontWeight.BOLD, color=TEKS),
                        ft.Text("Bayar menggunakan uang tunai", size=10, color=REDUP)], spacing=3, expand=True),
            indikator_tunai
        ])
    )
    kartu_qris = ft.Container(
        on_click=lambda e: pilih_metode("qris"), padding=13,
        border=ft.Border.all(1, "#E8DED3"), border_radius=14, bgcolor="#FFFFFF",
        content=ft.Row([
            ft.Icon(ft.Icons.QR_CODE_2, color=MARUN),
            ft.Column([ft.Text("QRIS", weight=ft.FontWeight.BOLD, color=TEKS),
                        ft.Text("Pindai dengan aplikasi pembayaran", size=10, color=REDUP)], spacing=3, expand=True),
            indikator_qris
        ])
    )

    tombol_buat = ft.Button(
        "Konfirmasi Pesanan", icon=ft.Icons.CHECK,
        style=ft.ButtonStyle(bgcolor=MARUN, color="#FFFFFF",
                            shape=ft.RoundedRectangleBorder(radius=13), padding=14)
    )

    # Memeriksa keranjang dan meja, membuat pesanan, lalu membuka status pesanan.
    def konfirmasi(e):
        if not keranjang:
            status.value = "Keranjang kosong."
            page.update()
            return
        if not pilihan_meja.value:
            status.value = "Pilih nomor meja terlebih dahulu."
            page.update()
            return
        tombol_buat.disabled = True
        page.update()
        try:
            order_id = order_service.buat_pesanan(
                pengguna, int(pilihan_meja.value), dict(keranjang), metode["value"]
            )
            if order_id is None:
                status.value = "Pesanan gagal dibuat. Periksa stok dan ketersediaan meja."
                tombol_buat.disabled = False
            else:
                keranjang.clear()
                page.navigate("/status-pesanan")
        except Exception as error:
            status.value = f"Checkout gagal: {error}"
            tombol_buat.disabled = False
            page.update()

    tombol_buat.on_click = konfirmasi

    # Menampilkan ringkasan, total, pilihan bayar, nomor meja, dan tombol konfirmasi.
    return ft.View(
        route="/checkout", bgcolor=KREM,
        appbar=ft.AppBar(title=ft.Text("Halo, " + pengguna.nama, color=TEKS), bgcolor=KREM),
        controls=[ft.Column([
            ft.Row([
                ft.TextButton("‹ Kembali", on_click=lambda e: page.navigate("/keranjang")),
                ft.Container(expand=True),
                ft.Text("Pembayaran", size=20, weight=ft.FontWeight.BOLD, color=TEKS)
            ]),
            ft.Container(
                padding=16, border_radius=17, bgcolor="#FFFFFF",
                border=ft.Border.all(1, "#E8DED3"),
                content=ft.Column([
                    ft.Text("Ringkasan Pesanan", size=16, weight=ft.FontWeight.BOLD, color=TEKS),
                    daftar_item,
                    ft.Divider(height=1, color="#E8DED3"),
                    ft.Row([ft.Text("Jumlah Item", color=REDUP), ft.Container(expand=True),
                            ft.Text(str(sum(keranjang.values())), weight=ft.FontWeight.BOLD)]),
                    ft.Row([ft.Text("Total Pembayaran", color=TEKS, weight=ft.FontWeight.BOLD),
                            ft.Container(expand=True), ft.Text(rupiah(total), size=18,
                                color=MARUN, weight=ft.FontWeight.BOLD)])
                ], spacing=9)
            ),
            ft.Text("Pilih Metode Pembayaran", size=16, weight=ft.FontWeight.BOLD, color=TEKS),
            kartu_tunai,
            kartu_qris,
            qris_panel,
            ft.Row([
                pilihan_meja,
                ft.IconButton(ft.Icons.REFRESH, tooltip="Perbarui meja",
                            on_click=perbarui_meja)
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            tombol_buat,
            status
        ], spacing=12, scroll=ft.ScrollMode.AUTO, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)]
    )
