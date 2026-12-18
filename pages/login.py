
import flet as ft
from services.auth_service import AuthService

# Halaman login: pengguna memasukkan username dan password untuk masuk ke aplikasi.


# Bagian utama halaman login.
def tampilkan_login(page, setelah_login, buka_register):

    auth = AuthService()

    # Kolom untuk memasukkan username.
    username = ft.TextField(
        label="Username",
        width=300,
        border_radius=10,
        prefix_icon=ft.Icons.PERSON_OUTLINE
    )

    # Kolom password dengan tombol untuk melihat atau menyembunyikan isinya.
    password = ft.TextField(
        label="Password",
        password=True,
        can_reveal_password=True,
        width=300,
        border_radius=10,
        prefix_icon=ft.Icons.LOCK_OUTLINE
    )

    pesan = ft.Text()

    # Memeriksa isian, mencocokkan akun, dan menampilkan hasil login.
    def proses_login(e):

        nama_user = username.value.strip()
        kata_sandi = password.value

        if not nama_user or not kata_sandi:
            pesan.value = "Username dan password wajib diisi!"
            page.update()
            return

        pengguna = auth.login(
            nama_user,
            kata_sandi
        )

        if pengguna is None:
            pesan.value = "Username atau password salah!"
            page.update()
            return

        pesan.value = "Login berhasil!"

        setelah_login(pengguna)

    # Membuat tampilan halaman login dan tautan menuju pendaftaran.
    return ft.View(
        route="/login",

        appbar=ft.AppBar(
            title=ft.Text("Layar Padang")
        ),

        controls=[
            ft.Column(
                controls=[
                    ft.Container(
                        width=360,
                        padding=15,
                        border_radius=10,
                        bgcolor="#FFFFFF",
                        shadow=ft.BoxShadow(
                            blur_radius=24, spread_radius=1,
                            color="#18000000", offset=ft.Offset(0, 8)
                        ),
                        content=ft.Column(
                            controls=[
                                ft.Container(
                                    width=64, height=64, border_radius=10,
                                    bgcolor="#F7E9E2",
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Text("🍲", size=30)
                                ),
                                ft.Text("LAYAR PADANG", size=13,
                                        color="#8B2525", weight=ft.FontWeight.BOLD),
                                ft.Text("Selamat datang", size=28,
                                        weight=ft.FontWeight.BOLD, color="#292321"),
                                ft.Text("Masuk untuk melanjutkan", color="#766D68"),
                                ft.Container(height=4),
                                username, password,
                                ft.Button("Masuk ke akun", width=300,
                                        on_click=proses_login,
                                        style=ft.ButtonStyle(
                                            bgcolor="#8B2525", color="#FFFFFF",
                                            shape=ft.RoundedRectangleBorder(radius=10),
                                            padding=15
                                        )),
                                pesan,
                                ft.Divider(),
                                ft.Text("Belum punya akun?", color="#766D68"),
                                ft.TextButton("Daftar akun baru",
                                            on_click=lambda e: buka_register(),
                                            style=ft.ButtonStyle(color="#8B2525"))
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=10
                        )
                    )
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                expand=True,
                spacing=20
            )
        ]
    )
