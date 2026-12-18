import flet as ft

from services.order_service import OrderService
from services.payment_service import PaymentService

# Halaman pembayaran penjual: memilih pesanan selesai dan mencatat uang yang diterima.


def tampilkan_pembayaran(page, pengguna):

    order_service = OrderService()
    payment_service = PaymentService()

    daftar_pesanan = order_service.ambil_semua_pesanan(pengguna)

    # Hanya menampilkan pesanan yang selesai dan belum dibayar.
    pesanan_selesai = [
        p for p in daftar_pesanan
        if p[5] == "selesai"
        and payment_service.ambil_status_pembayaran(p[0]) != "berhasil"
    ]

    # Pilihan pesanan yang akan dibayar.
    pilihan_pesanan = ft.Dropdown(
        label="Pilih Pesanan",
        options=[
            ft.DropdownOption(
                key=str(p[0]),
                text=f"Pesanan #{p[0]} - Meja {p[2]} - Rp{p[4]:,}".replace(",", ".")
            )
            for p in pesanan_selesai
        ]
    )

    # Metode pembayaran yang tercatat pada pesanan terpilih.
    metode_pembayaran = ft.Dropdown(
        label="Metode Pembayaran",
        disabled=True,
        options=[
            ft.DropdownOption(key="tunai", text="Tunai"),
            ft.DropdownOption(key="qris", text="QRIS")
        ]
    )
    # Kolom nominal uang yang diterima kasir.
    jumlah_bayar = ft.TextField(
        label="Jumlah Uang Dibayarkan",
        keyboard_type=ft.KeyboardType.NUMBER
    )

    pesan = ft.Text()
    rincian = ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
    # Gambar QRIS yang ditampilkan jika metode pesanan adalah QRIS.
    tampilan_qris = ft.Image(src="qris.jpeg", width=180, height=180,
                            fit=ft.BoxFit.CONTAIN, visible=False)

    # Mengisi metode dan nominal pembayaran sesuai pesanan yang dipilih.
    def pilih_pesanan(e):
        try:
            order_id = int(pilihan_pesanan.value)
        except (ValueError, TypeError):
            return
        metode = order_service.ambil_metode_pembayaran(order_id)
        metode_pembayaran.value = metode
        tampilan_qris.visible = metode == "qris"
        order = next((p for p in pesanan_selesai if p[0] == order_id), None)
        if order and metode == "qris":
            jumlah_bayar.value = str(order[4])
        else:
            jumlah_bayar.value = ""
        page.update()

    pilihan_pesanan.on_change = pilih_pesanan

    tombol_proses = ft.Button(
        "Proses Pembayaran"
    )

    def rupiah(angka):
        return f"Rp{angka:,}".replace(",", ".")

    # Memeriksa pembayaran lalu menyimpan hasilnya.
    def proses_pembayaran(e):

        if not pilihan_pesanan.value:
            pesan.value = "Pilih pesanan terlebih dahulu."
            page.update()
            return

        if not metode_pembayaran.value:
            pesan.value = "Pilih metode pembayaran."
            page.update()
            return

        try:
            uang = int(jumlah_bayar.value)
        except (ValueError, TypeError):
            pesan.value = "Masukkan nominal yang valid."
            page.update()
            return

        tombol_proses.disabled = True
        pesan.value = "Memproses pembayaran..."
        page.update()

        try:
            hasil = payment_service.proses_pembayaran(
                pengguna,
                int(pilihan_pesanan.value),
                metode_pembayaran.value,
                uang
            )

            if hasil:

                pesan.value = "Pembayaran berhasil!"

                rincian.controls = [
                    ft.Text(
                        f"Total Tagihan: {rupiah(hasil['total_tagihan'])}"
                    ),
                    ft.Text(
                        f"Uang Diterima: {rupiah(hasil['jumlah_bayar'])}"
                    ),
                    ft.Text(
                        f"Kembalian: {rupiah(hasil['kembalian'])}",
                        size=20,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(f"Metode: {hasil['metode'].upper()}")
                ]

            else:
                pesan.value = "Pembayaran gagal."
                tombol_proses.disabled = False

        except Exception as error:
            pesan.value = f"Terjadi kesalahan: {error}"
            tombol_proses.disabled = False

        page.update()

    tombol_proses.on_click = proses_pembayaran

    # Menyusun halaman pembayaran penjual dan menampilkan hasil transaksi.
    return ft.View(
        route="/pembayaran",

        appbar=ft.AppBar(
            title=ft.Text("Pembayaran")
        ),

        controls=[
            ft.Column(
                controls=[
                    ft.Text(
                        "Form Pembayaran",
                        size=24
                    ),

                    pilihan_pesanan,
                    metode_pembayaran,
                    tampilan_qris,
                    jumlah_bayar,

                    tombol_proses,
                    pesan,
                    rincian,

                    ft.Button(
                        "Kembali",
                        on_click=lambda e: page.navigate("/penjual")
                    )
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH
            )
        ]
    )
