import flet as ft
from services.menu_service import MenuService
from services.order_service import OrderService
from services.payment_service import PaymentService

# Halaman kasir cepat: penjual memilih menu, menerima pembayaran, dan menyimpan transaksi.


MARUN = "#970909"
KREM = "#F8F5EF"
TEKS = "#2C2622"
REDUP = "#81766F"
HIJAU = "#27813A"


def tampilkan_kasir_cepat(page, pengguna):
    menu_service = MenuService()
    order_service = OrderService()
    payment_service = PaymentService()
    menus = menu_service.ambil_semua_menu()
    cart = {}
    selected_method = {"value": "tunai"}
    # Kolom pencarian dan area daftar menu.
    search = ft.TextField(hint_text="Cari menu...", prefix_icon=ft.Icons.SEARCH,
                        border_radius=10, bgcolor="#FFFFFF")
    products = ft.Column(spacing=9, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
    cart_view = ft.Column(spacing=5)
    total_text = ft.Text("Rp 0", size=20, color=MARUN, weight=ft.FontWeight.BOLD)
    # Kolom uang yang diterima dan nama pelanggan opsional.
    amount = ft.TextField(label="Nominal diterima", keyboard_type=ft.KeyboardType.NUMBER)
    customer_name = ft.TextField(label="Nama pelanggan (opsional)", border_radius=10)
    message = ft.Text(size=12, color=HIJAU)
    qris_image = ft.Image(src="qris.jpeg", width=160, height=180,
                        fit=ft.BoxFit.CONTAIN, visible=False)

    # Mengubah angka menjadi tulisan berformat rupiah.
    def rupiah(n):
        return f"Rp {n:,}".replace(",", ".")

    # Menghitung jumlah tagihan dari isi keranjang kasir.
    def total_cart():
        prices = {row[0]: row[2] for row in menus}
        return sum(prices.get(mid, 0) * count for mid, count in cart.items())

    # Menampilkan daftar menu yang cocok dengan pencarian.
    def render_products(e=None, update=True):
        products.controls.clear()
        query = (search.value or "").strip().lower()
        for row in menus:
            mid, name, price, desc, category = row
            if query and query not in f"{name} {category} {desc or ''}".lower():
                continue
            stock = menu_service.ambil_stok_menu(mid)
            count = cart.get(mid, 0)
            image_path = menu_service.ambil_gambar_menu(mid)
            image = ft.Image(src=image_path, width=60, height=60,
                            fit=ft.BoxFit.COVER, border_radius=10) if image_path else ft.Icon(
                                ft.Icons.RESTAURANT, color=MARUN, size=25)
            products.controls.append(ft.Container(
                padding=10, border_radius=10, bgcolor="#FFFFFF",
                border=ft.Border.all(3, "#E8DED3"),
                content=ft.Row([
                    image,
                    ft.Column([
                        ft.Text(f"Stok: {stock}", size=10, color=HIJAU),
                        ft.Text(name, size=14, color=TEKS, weight=ft.FontWeight.BOLD),
                        ft.Text(rupiah(price), size=12, color=MARUN)
                    ], spacing=3, expand=True),
                    ft.IconButton(ft.Icons.REMOVE_CIRCLE_OUTLINE,
                                on_click=lambda e, item_id=mid: change(item_id, -1),
                                icon_color=MARUN),
                    ft.Text(str(count), size=13, weight=ft.FontWeight.BOLD),
                    ft.IconButton(ft.Icons.ADD_SHOPPING_CART,
                                on_click=lambda e, item_id=mid: change(item_id, 1),
                                icon_color=MARUN, disabled=stock <= count)
                ], spacing=4)
            ))
        render_cart()
        if update:
            page.update()

    # Memperbarui isi keranjang dan total tagihan yang terlihat.
    def render_cart():
        cart_view.controls.clear()
        price_map = {row[0]: row[2] for row in menus}
        name_map = {row[0]: row[1] for row in menus}
        for mid, count in cart.items():
            cart_view.controls.append(ft.Text(
                f"{name_map[mid]} × {count}  {rupiah(price_map[mid] * count)}",
                size=11, color=TEKS
            ))
        total_text.value = rupiah(total_cart())
        if selected_method["value"] == "qris":
            amount.value = str(total_cart()) if cart else ""

    # Menambah atau mengurangi jumlah menu di keranjang kasir.
    def change(mid, delta):
        new_count = cart.get(mid, 0) + delta
        stock = menu_service.ambil_stok_menu(mid)
        if new_count <= 0:
            cart.pop(mid, None)
        elif new_count <= stock:
            cart[mid] = new_count
        render_products()

    search.on_change = render_products

    # Menyimpan pilihan tunai atau QRIS.
    def choose_method(method):
        selected_method["value"] = method
        amount.value = str(total_cart()) if method == "qris" and cart else ""
        qris_image.visible = method == "qris"
        cash_card.border = ft.Border.all(3, MARUN if method == "tunai" else "#E8DED3")
        qris_card.border = ft.Border.all(3, MARUN if method == "qris" else "#E8DED3")
        cash_card.bgcolor = "#F6E8E6" if method == "tunai" else "#FFFFFF"
        qris_card.bgcolor = "#F6E8E6" if method == "qris" else "#FFFFFF"
        page.update()

    # Tombol pilihan pembayaran tunai dan QRIS.
    cash_card = ft.Container(
        on_click=lambda e: choose_method("tunai"), padding=11,
        border=ft.Border.all(3, MARUN), border_radius=10, bgcolor="#F6E8E6",
        content=ft.Row([ft.Icon(ft.Icons.PAYMENTS_OUTLINED, color=MARUN),
                        ft.Text("Tunai", expand=True, color=TEKS, weight=ft.FontWeight.BOLD),
                        ft.Icon(ft.Icons.RADIO_BUTTON_CHECKED, color=MARUN)])
    )
    qris_card = ft.Container(
        on_click=lambda e: choose_method("qris"), padding=11,
        border=ft.Border.all(3, "#E8DED3"), border_radius=10, bgcolor="#FFFFFF",
        content=ft.Row([ft.Icon(ft.Icons.QR_CODE_2, color=MARUN),
                        ft.Text("QRIS", expand=True, color=TEKS, weight=ft.FontWeight.BOLD),
                        ft.Icon(ft.Icons.RADIO_BUTTON_UNCHECKED, color=REDUP)])
    )

    # Memeriksa pembayaran dan mencatat transaksi kasir.
    def complete_sale(e):
        if not cart:
            message.value = "Pilih menu terlebih dahulu."
            page.update()
            return
        try:
            amount_received = int(amount.value)
        except (ValueError, TypeError):
            message.value = "Masukkan nominal pembayaran yang valid."
            page.update()
            return
        total = total_cart()
        if (selected_method["value"] == "tunai" and amount_received < total) or (
            selected_method["value"] == "qris" and amount_received != total
        ):
            message.value = "Nominal pembayaran belum sesuai total."
            page.update()
            return
        order_id = order_service.buat_pesanan_kasir(
            pengguna, dict(cart), customer_name.value or "", selected_method["value"]
        )
        if order_id is None:
            message.value = "Penjualan gagal. Periksa stok menu."
            page.update()
            return
        result = payment_service.proses_pembayaran(
            pengguna, order_id, selected_method["value"], amount_received
        )
        if result:
            change_back = result["kembalian"]
            cart.clear()
            message.value = f"Transaksi selesai · ORD-{order_id:06d} · Kembalian {rupiah(change_back)}"
            render_products()
        else:
            message.value = "Pesanan tercatat, pembayaran belum berhasil."
        page.update()

    render_products(update=False)
    # Menyusun halaman kasir cepat: menu, keranjang, pembayaran, dan konfirmasi.
    return ft.View(
        route="/kasir", bgcolor=KREM,
        appbar=ft.AppBar(title=ft.Text("Toko: Layar Padang", color=TEKS), bgcolor=KREM),
        controls=[ft.Column([
            ft.Row([ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda e: page.navigate("/penjual")),
                    ft.Text("Kasir Cepat", size=18, weight=ft.FontWeight.BOLD, color=TEKS),
                    ft.Container(expand=True),
                    ft.IconButton(ft.Icons.RECEIPT_LONG, tooltip="Pembayaran pesanan",
                                on_click=lambda e: page.navigate("/pembayaran"))]),
            customer_name,
            search,
            products,
            ft.Container(padding=14, border_radius=10, bgcolor="#FFFFFF",
                        border=ft.Border.all(3, "#E8DED3"),
                        content=ft.Column([
                            ft.Text("Keranjang Kasir", size=15, weight=ft.FontWeight.BOLD, color=TEKS),
                            cart_view,
                            ft.Row([ft.Text("Total", color=REDUP), ft.Container(expand=True), total_text]),
                            ft.Text("Metode Bayar", size=13, weight=ft.FontWeight.BOLD, color=TEKS),
                            cash_card, qris_card,
                            ft.Row([qris_image, amount], alignment=ft.MainAxisAlignment.CENTER),
                            ft.Button("Selesaikan Pembayaran", icon=ft.Icons.CHECK,
                                        on_click=complete_sale,
                                        style=ft.ButtonStyle(bgcolor=MARUN, color="#FFFFFF",
                                                            shape=ft.RoundedRectangleBorder(radius=10), padding=13)),
                            message
                        ], spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)),
        ], spacing=10, scroll=ft.ScrollMode.AUTO, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)]
    )
