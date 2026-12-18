import flet as ft

from services.menu_service import MenuService

# Halaman penjual untuk melihat, menambah, mengubah, menghapus menu, dan mengatur stok.


def tampilkan_kelola_menu(page, pengguna):

    menu_service = MenuService()

    # Kolom untuk mengisi atau mengubah informasi menu.
    id_menu = ft.TextField(
        label="ID Menu",
        read_only=True
    )

    nama_menu = ft.TextField(
        label="Nama Menu"
    )

    harga = ft.TextField(
        label="Harga"
    )

    deskripsi = ft.TextField(
        label="Deskripsi"
    )

    kategori = ft.TextField(
        label="Kategori"
    )

    pesan = ft.Text()

    daftar_menu = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    # Mengubah angka harga menjadi format rupiah.
    def format_rupiah(angka):
        return f"Rp{angka:,}".replace(",", ".")

    # Mengubah stok menu lalu memperbarui daftar menu.
    def ubah_stok(menu_id, delta):
        if menu_service.ubah_stok(pengguna, menu_id, delta):
            pesan.value = "Stok berhasil diperbarui."
            perbarui_daftar()
        else:
            pesan.value = "Stok tidak dapat diubah."
            page.update()

    # Mengisi form dengan menu yang dipilih agar bisa diedit atau dihapus.
    # Menyalin data menu terpilih ke kolom form.
    def pilih_menu(menu_id, nama, harga_menu, deskripsi_menu, kategori_menu):

        id_menu.value = str(menu_id)
        nama_menu.value = nama
        harga.value = str(harga_menu)
        deskripsi.value = deskripsi_menu or ""
        kategori.value = kategori_menu or ""

        pesan.value = f"Menu ID {menu_id} dipilih."
        form_menu.visible = True

        page.update()

    # Mengosongkan kolom form setelah selesai atau batal mengedit.
    # Mengosongkan kolom form.
    def reset_form(e=None):

        id_menu.value = ""
        nama_menu.value = ""
        harga.value = ""
        deskripsi.value = ""
        kategori.value = ""

        pesan.value = ""
        form_menu.visible = False

        page.update()

    # Memuat ulang daftar menu di halaman.
    def perbarui_daftar(update=True):

        daftar_menu.controls.clear()

        data_menu = menu_service.ambil_semua_menu()

        if not data_menu:
            daftar_menu.controls.append(
                ft.Text("Belum ada menu.")
            )

        for data in data_menu:

            menu_id = data[0]
            nama = data[1]
            harga_menu = data[2]
            deskripsi_menu = data[3]
            kategori_menu = data[4]
            gambar_path = menu_service.ambil_gambar_menu(menu_id)
            stok = menu_service.ambil_stok_menu(menu_id)

            gambar = ft.Image(src=gambar_path, width=66, height=66,
                            fit=ft.BoxFit.COVER, border_radius=10) if gambar_path else ft.Icon(
                                ft.Icons.RESTAURANT, size=30, color="#970909")

            daftar_menu.controls.append(
                ft.Container(
                    padding=13, border_radius=10, bgcolor="#FFFFFF",
                    border=ft.Border.all(3, "#E8DED3"),
                    content=ft.Column([
                        ft.Row([
                            ft.Container(width=64, height=64, border_radius=10,
                                        bgcolor="#F2E9DF", alignment=ft.Alignment.CENTER,
                                        content=gambar, clip_behavior=ft.ClipBehavior.ANTI_ALIAS),
                            ft.Column([
                                ft.Row([
                                    ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                                border_radius=10, bgcolor="#F2EEE8",
                                                content=ft.Text(kategori_menu or "Menu", size=10, color="#81766F")),
                                    ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                                border_radius=10, bgcolor="#DDF7E5",
                                                content=ft.Text(f"Stok: {stok}", size=10, color="#27813A"))
                                ], spacing=5),
                                ft.Text(nama, size=15, weight=ft.FontWeight.BOLD, color="#2C2622"),
                                ft.Text(format_rupiah(harga_menu), size=13, color="#970909",
                                        weight=ft.FontWeight.BOLD)
                            ], spacing=5, expand=True),
                            ft.IconButton(ft.Icons.EDIT_OUTLINED, tooltip="Edit",
                                on_click=lambda e, mid=menu_id, n=nama, h=harga_menu, d=deskripsi_menu, k=kategori_menu:
                                    pilih_menu(mid, n, h, d, k)),
                            ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip="Hapus",
                                icon_color="#970909",
                                on_click=lambda e, mid=menu_id, n=nama, h=harga_menu, d=deskripsi_menu, k=kategori_menu:
                                    hapus_menu_kartu(e, mid, n, h, d, k))
                        ], spacing=8),
                        ft.Divider(height=1, color="#E8DED3"),
                        ft.Row([
                            ft.Text("Stok tersedia", size=11, color="#81766F"),
                            ft.Container(expand=True),
                            ft.IconButton(ft.Icons.REMOVE_CIRCLE_OUTLINE, icon_color="#970909",
                                        on_click=lambda e, mid=menu_id: ubah_stok(mid, -1)),
                            ft.Text(str(stok), size=13, weight=ft.FontWeight.BOLD),
                            ft.IconButton(ft.Icons.ADD_CIRCLE_OUTLINE, icon_color="#27813A",
                                        on_click=lambda e, mid=menu_id: ubah_stok(mid, 1))
                        ], spacing=2)
                    ], spacing=7, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
                )
            )

        if update:
            page.update()

    # Memeriksa isian lalu menyimpan menu baru.
    def tambah(e):

        try:
            if not nama_menu.value.strip():
                pesan.value = "Nama menu wajib diisi!"

            elif not harga.value.strip() or int(harga.value) <= 0:
                pesan.value = "Harga harus berupa angka positif!"

            elif not kategori.value.strip():
                pesan.value = "Kategori wajib diisi!"

            else:
                berhasil = menu_service.tambah_menu(
                    pengguna,
                    nama_menu.value.strip(),
                    int(harga.value),
                    deskripsi.value.strip(),
                    kategori.value.strip()
                )

                if berhasil is False:
                    pesan.value = "Menu gagal ditambahkan!"
                else:
                    pesan.value = "Menu berhasil ditambahkan!"
                    reset_form()

                    perbarui_daftar()

        except ValueError:
            pesan.value = "Harga harus berupa angka!"

        page.update()

    # Menyimpan perubahan pada menu yang dipilih.
    def ubah(e):

        try:
            if not id_menu.value:
                pesan.value = "Pilih menu terlebih dahulu!"

            elif not nama_menu.value.strip():
                pesan.value = "Nama menu wajib diisi!"

            elif not harga.value.strip() or int(harga.value) <= 0:
                pesan.value = "Harga harus berupa angka positif!"

            elif not kategori.value.strip():
                pesan.value = "Kategori wajib diisi!"

            else:
                berhasil = menu_service.ubah_menu(
                    pengguna,
                    int(id_menu.value),
                    nama_menu.value.strip(),
                    int(harga.value),
                    deskripsi.value.strip(),
                    kategori.value.strip()
                )

                if berhasil:
                    pesan.value = "Menu berhasil diperbarui!"
                    reset_form()
                    perbarui_daftar()
                else:
                    pesan.value = "Menu tidak ditemukan atau gagal diubah!"

        except ValueError:
            pesan.value = "Harga atau ID menu tidak valid!"

        page.update()

    # Menghapus menu yang dipilih.
    def hapus(e):

        if not id_menu.value:
            pesan.value = "Pilih menu yang ingin dihapus!"
            page.update()
            return

        menu_id = int(id_menu.value)
        nama = nama_menu.value

        def batal(e):
            page.pop_dialog()

        def konfirmasi_hapus(e):

            page.pop_dialog()

            try:
                berhasil = menu_service.hapus_menu(
                    pengguna,
                    menu_id
                )

                if berhasil:
                    pesan.value = f"Menu {nama} berhasil dihapus!"
                    reset_form()
                    perbarui_daftar()
                else:
                    pesan.value = "Menu gagal dihapus!"

            except Exception:
                pesan.value = (
                    "Menu tidak bisa dihapus karena sudah "
                    "digunakan dalam pesanan."
                )

            page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Konfirmasi Hapus Menu"),
            content=ft.Text(
                f"Apakah kamu yakin ingin menghapus {nama}?"
            ),
            actions=[
                ft.TextButton(
                    "Batal",
                    on_click=batal
                ),
                ft.TextButton(
                    "Ya, Hapus",
                    on_click=konfirmasi_hapus
                )
            ],
            actions_alignment=ft.MainAxisAlignment.END
        )

        page.show_dialog(dialog)

    # Mengisi data menu pada form sebelum menu dihapus.
    def hapus_menu_kartu(e, menu_id, nama, harga_menu, deskripsi_menu, kategori_menu):
        pilih_menu(menu_id, nama, harga_menu, deskripsi_menu, kategori_menu)
        hapus(e)

    # Membuka atau menutup form menu.
    def toggle_form(e):
        form_menu.visible = not form_menu.visible
        page.update()

    form_menu = ft.Container(
        visible=False, padding=14, border_radius=10, bgcolor="#FFFFFF",
        border=ft.Border.all(3, "#E8DED3"),
        content=ft.Column([
            ft.Text("Tambah / Edit Menu", size=15, weight=ft.FontWeight.BOLD),
            id_menu, nama_menu, harga, deskripsi, kategori,
            ft.Row([
                ft.Button("Simpan Menu", on_click=tambah),
                ft.Button("Simpan Perubahan", on_click=ubah),
                ft.TextButton("Reset", on_click=reset_form)
            ], wrap=True)
        ], spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
    )

    perbarui_daftar(update=False)

    # Menyusun halaman kelola menu, form, dan daftar menu.
    return ft.View(
        route="/kelola-menu",

        appbar=ft.AppBar(
            title=ft.Text("Kelola Menu")
        ),

        bgcolor="#F8F5EF",
        controls=[
            ft.Column(
                controls=[
                    ft.Row([
                        ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda e: page.navigate("/penjual")),
                        ft.Text("Kelola Menu & Stok", size=19, weight=ft.FontWeight.BOLD),
                        ft.Container(expand=True)
                    ]),
                    ft.Button("+ Tambah Menu Baru", on_click=toggle_form,
                            style=ft.ButtonStyle(bgcolor="#970909", color="#FFFFFF",
                                                    shape=ft.RoundedRectangleBorder(radius=10), padding=13)),
                    form_menu,

                    pesan,
                    ft.Text("Daftar Menu", size=17, weight=ft.FontWeight.BOLD),

                    ft.Button(
                        "Refresh Daftar",
                        on_click=lambda e: perbarui_daftar()
                    ),

                    daftar_menu,

                ],
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH
            )
        ]
    )
