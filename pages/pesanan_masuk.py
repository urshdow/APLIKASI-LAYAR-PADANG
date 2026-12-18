import flet as ft
from services.menu_service import MenuService
from services.order_service import OrderService

# Halaman penjual untuk melihat pesanan masuk, detail menu, dan mengubah status pesanan.


MARUN = "#970909"
KREM = "#F8F5EF"
HIJAU = "#27813A"
TEKS = "#2C2622"
REDUP = "#81766F"


def tampilkan_pesanan_masuk(page, pengguna):
    orders = OrderService()
    menu_service = MenuService()
    menu_id_by_name = {item[1]: item[0] for item in menu_service.ambil_semua_menu()}
    selected_status = {"value": "menunggu"}
    selected_source = {"value": "Semua"}
    daftar = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
    status_tabs = ft.Row(spacing=0)
    source_chips = ft.Row(spacing=8, scroll=ft.ScrollMode.AUTO)
    pesan = ft.Text(size=12, color=HIJAU)

    # Menampilkan harga dalam format rupiah.
    def rupiah(n):
        return f"Rp {n:,}".replace(",", ".")

    # Menampilkan nama menu dan jumlah yang dipesan.
    def tampilan_menu_dipesan(detail):
        kartu_menu = []
        for nama_menu, jumlah, _ in detail:
            menu_id = menu_id_by_name.get(nama_menu)
            gambar_path = menu_service.ambil_gambar_menu(menu_id) if menu_id is not None else None
            isi = []
            if gambar_path:
                isi.append(ft.Image(
                    src=gambar_path, width=42, height=42,
                    fit=ft.BoxFit.COVER, border_radius=10
                ))
            isi.append(ft.Text(
                f"{nama_menu} ×{jumlah}", size=11,
                color=MARUN, weight=ft.FontWeight.BOLD
            ))
            kartu_menu.append(ft.Container(
                padding=6, border_radius=10, bgcolor="#FFF3E8",
                border=ft.Border.all(3, "#F0D9C5"),
                content=ft.Row(isi, spacing=7, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            ))
        return ft.Row(kartu_menu, spacing=6, run_spacing=6, wrap=True)

    # Menampilkan pesanan sesuai status atau sumber yang dipilih.
    def render():
        semua = orders.ambil_semua_pesanan(pengguna)
        counts = {s: sum(1 for o in semua if o[5] == s)
                for s in ("menunggu", "diproses", "selesai")}
        status_tabs.controls.clear()
        for key, label in (("menunggu", "Masuk"), ("diproses", "Diproses"), ("selesai", "Selesai")):
            aktif = selected_status["value"] == key
            status_tabs.controls.append(ft.Container(
                expand=True, alignment=ft.Alignment.CENTER,
                padding=ft.Padding.symmetric(vertical=11),
                border=ft.Border.only(bottom=ft.BorderSide(3, MARUN if aktif else "#E8DED3")),
                on_click=lambda e, v=key: pilih_status(v),
                content=ft.Text(f"{label} ({counts[key]})", size=12,
                                color=MARUN if aktif else REDUP,
                                weight=ft.FontWeight.BOLD if aktif else ft.FontWeight.NORMAL)
            ))
        source_chips.controls.clear()
        for label in ("Semua", "Pembeli", "Kasir Penjual"):
            aktif = selected_source["value"] == label
            source_chips.controls.append(ft.Button(
                label, on_click=lambda e, v=label: pilih_sumber(v),
                style=ft.ButtonStyle(bgcolor=MARUN if aktif else "#FFFFFF",
                                    color="#FFFFFF" if aktif else REDUP,
                                    side=ft.BorderSide(3, "#E8DED3"),
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    padding=ft.Padding.symmetric(horizontal=14, vertical=8))
            ))

        daftar.controls.clear()
        filtered = [o for o in semua if o[5] == selected_status["value"]]
        if selected_source["value"] != "Semua":
            wanted = "kasir" if selected_source["value"] == "Kasir Penjual" else "pembeli"
            filtered = [o for o in filtered if orders.ambil_sumber_pesanan(o[0]) == wanted]
        if not filtered:
            daftar.controls.append(ft.Container(
                padding=25, border_radius=10, bgcolor="#FFFFFF",
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Column([
                    ft.Icon(ft.Icons.RECEIPT_LONG, size=30, color=REDUP),
                    ft.Text(f"Belum ada pesanan berstatus {label_status(selected_status['value'])}.",
                            size=12, color=REDUP, text_align=ft.TextAlign.CENTER)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8)
            ))
        for order_id, buyer, table, date, total, status in filtered:
            detail = orders.ambil_detail_pesanan(pengguna, order_id)
            method = orders.ambil_metode_pembayaran(order_id) or "tunai"
            badge_bg = "#DDF7E5" if status == "selesai" else "#FFF0D6"
            badge_color = HIJAU if status == "selesai" else "#91600A"
            controls = [
                ft.Row([
                    ft.Text(f"ORD-{order_id:06d}", size=12, color=REDUP),
                    ft.Container(expand=True),
                    ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                border_radius=10, bgcolor=badge_bg,
                                content=ft.Text("Pesanan " + status.title(), size=10,
                                                color=badge_color, weight=ft.FontWeight.BOLD))
                ]),
                ft.Text(buyer, size=14, color=TEKS, weight=ft.FontWeight.BOLD),
                ft.Text(f"Meja {table} · {method.upper()} · {date}", size=10, color=REDUP),
                tampilan_menu_dipesan(detail),
                ft.Divider(height=1, color="#E8DED3"),
                ft.Row([
                    ft.Text(rupiah(total), size=14, color=MARUN, weight=ft.FontWeight.BOLD),
                    ft.Container(expand=True),
                    ft.TextButton("Lihat rincian", on_click=lambda e, oid=order_id: lihat_detail(oid))
                ])
            ]
            if status == "menunggu":
                controls.append(ft.Button("Proses Pesanan", icon=ft.Icons.PLAY_ARROW,
                                        on_click=lambda e, oid=order_id: ubah_status(oid, "diproses"),
                                        style=ft.ButtonStyle(bgcolor=MARUN, color="#FFFFFF",
                                                                shape=ft.RoundedRectangleBorder(radius=10))))
            elif status == "diproses":
                controls.append(ft.Button("Selesaikan Pesanan", icon=ft.Icons.CHECK,
                                        on_click=lambda e, oid=order_id: ubah_status(oid, "selesai"),
                                        style=ft.ButtonStyle(bgcolor=HIJAU, color="#FFFFFF",
                                                                shape=ft.RoundedRectangleBorder(radius=10))))
            daftar.controls.append(ft.Container(
                padding=13, border_radius=10, bgcolor="#FFFFFF",
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Column(controls, spacing=8,
                                horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
            ))
        page.update()

    # Menyiapkan tulisan status yang mudah dibaca.
    def label_status(status):
        return {"menunggu": "Masuk", "diproses": "Diproses", "selesai": "Selesai"}.get(status, status)

    # Mengubah status yang sedang dipakai untuk menyaring pesanan.
    # Memilih tab status pesanan yang ingin dilihat.
    def pilih_status(status):
        selected_status["value"] = status
        render()

    # Menyaring pesanan berdasarkan asal pesanan.
    # Memilih asal pesanan yang ingin dilihat.
    def pilih_sumber(source):
        selected_source["value"] = source
        render()

    # Meminta layanan pesanan mengubah status pesanan.
    def ubah_status(order_id, status):
        ok = orders.ubah_status_pesanan(pengguna, order_id, status)
        pesan.value = "Status pesanan diperbarui." if ok else "Status gagal diperbarui."
        render()

    # Membuka detail menu untuk pesanan yang dipilih.
    def lihat_detail(order_id):
        detail = orders.ambil_detail_pesanan(pengguna, order_id)
        message = "\n".join(f"{name} × {qty} — {rupiah(subtotal)}" for name, qty, subtotal in detail)
        page.show_dialog(ft.AlertDialog(
            title=ft.Text(f"Rincian ORD-{order_id:06d}"),
            content=ft.Text(message or "Tidak ada rincian."),
            actions=[ft.TextButton("Tutup", on_click=lambda e: page.pop_dialog())]
        ))

    # Menyiapkan tab status dan pilihan sumber saat halaman pertama dibuka.
    def render_awal():
        # Bangun kontrol awal tanpa memanggil update sebelum View terpasang.
        semua = orders.ambil_semua_pesanan(pengguna)
        for key, label in (("menunggu", "Masuk"), ("diproses", "Diproses"), ("selesai", "Selesai")):
            aktif = selected_status["value"] == key
            status_tabs.controls.append(ft.Container(
                expand=True, alignment=ft.Alignment.CENTER,
                padding=ft.Padding.symmetric(vertical=11),
                border=ft.Border.only(bottom=ft.BorderSide(3, MARUN if aktif else "#E8DED3")),
                on_click=lambda e, v=key: pilih_status(v),
                content=ft.Text(f"{label} ({sum(1 for o in semua if o[5] == key)})",
                                size=12, color=MARUN if aktif else REDUP,
                                weight=ft.FontWeight.BOLD if aktif else ft.FontWeight.NORMAL)
            ))
        for label in ("Semua", "Pembeli", "Kasir Penjual"):
            source_chips.controls.append(ft.Button(label,
                on_click=lambda e, v=label: pilih_sumber(v),
                style=ft.ButtonStyle(bgcolor=MARUN if label == "Semua" else "#FFFFFF",
                                    color="#FFFFFF" if label == "Semua" else REDUP,
                                    side=ft.BorderSide(3, "#E8DED3"),
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    padding=ft.Padding.symmetric(horizontal=14, vertical=8))))
        # Siapkan daftar pertama tanpa mengirim update ke halaman lebih dulu.
        all_rows = [o for o in semua if o[5] == selected_status["value"]]
        if not all_rows:
            daftar.controls.append(ft.Container(padding=24, border_radius=10, bgcolor="#FFFFFF",
                                                content=ft.Text("Belum ada pesanan masuk.", color=REDUP)))
        for oid, buyer, table, date, total, status in all_rows:
            items = orders.ambil_detail_pesanan(pengguna, oid)
            daftar.controls.append(ft.Container(
                padding=13, border_radius=10, bgcolor="#FFFFFF", border=ft.Border.all(3, "#E8DED3"),
                content=ft.Column([
                    ft.Text(f"ORD-{oid:06d} · {buyer}", size=14, weight=ft.FontWeight.BOLD, color=TEKS),
                    ft.Text(f"Meja {table} · {date}", size=10, color=REDUP),
                    tampilan_menu_dipesan(items),
                    ft.Text(rupiah(total), size=14, color=MARUN, weight=ft.FontWeight.BOLD),
                    ft.Button("Proses Pesanan" if status == "menunggu" else "Selesaikan Pesanan",
                            on_click=lambda e, order_id=oid, new_status="diproses" if status == "menunggu" else "selesai": ubah_status(order_id,new_status),
                            style=ft.ButtonStyle(bgcolor=MARUN, color="#FFFFFF",
                                                    shape=ft.RoundedRectangleBorder(radius=10)))
                ], spacing=7, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
            ))

    def rupiah(n):
        return f"Rp {n:,}".replace(",", ".")

    render_awal()
    # Menyusun halaman daftar pesanan dan tombol untuk memfilter pesanan.
    return ft.View(
        route="/pesanan-masuk", bgcolor=KREM,
        appbar=ft.AppBar(title=ft.Text("Toko: Layar Padang", color=TEKS), bgcolor=KREM,
        actions=[ft.IconButton(ft.Icons.HOME_OUTLINED, tooltip="Beranda penjual",
                                on_click=lambda e: page.navigate("/penjual"))]),
        controls=[ft.Column([
            ft.Row([ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda e: page.navigate("/penjual")),
                    ft.Text("Daftar Pesanan", size=18, color=TEKS, weight=ft.FontWeight.BOLD),
                    ft.Container(expand=True), ft.IconButton(ft.Icons.REFRESH, on_click=lambda e: render())]),
            status_tabs,
            source_chips,
            pesan,
            daftar
        ], spacing=10, scroll=ft.ScrollMode.AUTO, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)]
    )
