
import flet as ft
from services.user_service import UserService

# Halaman pendaftaran pembeli untuk mengisi data dan membuat akun baru.


# Bagian utama halaman pendaftaran.
def tampilkan_register(page):

    user_service = UserService()

    # Kolom data akun: nama, username, password, dan konfirmasi password.
    nama = ft.TextField(
        label="Nama Lengkap",
        width=300,
        border_radius=12
    )

    username = ft.TextField(
        label="Username",
        width=300,
        border_radius=12
    )

    password = ft.TextField(
        label="Password",
        password=True,
        can_reveal_password=True,
        width=300,
        border_radius=12
    )

    konfirmasi_password = ft.TextField(
        label="Konfirmasi Password",
        password=True,
        can_reveal_password=True,
        width=300,
        border_radius=12
    )

    pesan = ft.Text()

    # Memeriksa data, membuat akun pembeli, dan menampilkan pesan hasil.
    def proses_register(e):

        nama_user = nama.value.strip()
        username_user = username.value.strip()
        password_user = password.value
        konfirmasi = konfirmasi_password.value

        if not nama_user or not username_user or not password_user:
            pesan.value = "Semua kolom wajib diisi!"
            page.update()
            return

        if len(username_user) < 3:
            pesan.value = "Username minimal 3 karakter!"
            page.update()
            return

        if len(password_user) < 6:
            pesan.value = "Password minimal 6 karakter!"
            page.update()
            return

        if password_user != konfirmasi:
            pesan.value = "Konfirmasi password tidak cocok!"
            page.update()
            return

        try:
            user_service.tambah_user(
                nama_user,
                username_user,
                password_user,
                "pembeli"
            )

            pesan.value = (
                "Pendaftaran berhasil! "
                "Silakan login menggunakan akun baru."
            )

            nama.value = ""
            username.value = ""
            password.value = ""
            konfirmasi_password.value = ""

            tombol_daftar.disabled = True

        except ValueError as error:
            if str(error) == "Username sudah digunakan!":
                pesan.value = str(error)
            else:
                pesan.value = f"Pendaftaran gagal: {error}"

        except Exception as error:
            pesan.value = f"Pendaftaran gagal: {error}"

        page.update()

    # Tombol untuk mengirim data pendaftaran.
    tombol_daftar = ft.Button(
        "Buat akun",
        width=300,
        on_click=proses_register,
        style=ft.ButtonStyle(
            bgcolor="#8B2525", color="#FFFFFF",
            shape=ft.RoundedRectangleBorder(radius=12), padding=15
        )
    )

    # Membuat tampilan pendaftaran dan tautan kembali ke login.
    return ft.View(
        route="/register",

        appbar=ft.AppBar(
            title=ft.Text("Registrasi Layar Padang")
        ),

        controls=[
            ft.Column(
                controls=[
                    ft.Container(
                        width=360, padding=26, border_radius=22, bgcolor="#FFFFFF",
                        shadow=ft.BoxShadow(blur_radius=24, spread_radius=1,
                                            color="#18000000", offset=ft.Offset(0, 8)),
                        content=ft.Column(
                            controls=[
                                ft.Text("BUAT AKUN", size=13, color="#8B2525",
                                        weight=ft.FontWeight.BOLD),
                                ft.Text("Daftar sekarang", size=27,
                                        weight=ft.FontWeight.BOLD, color="#292321"),
                                ft.Text("Isi data diri untuk mulai memesan.", color="#766D68"),
                                nama, username, password, konfirmasi_password,
                                tombol_daftar,
                                pesan,
                                ft.TextButton("Kembali ke login",
                                            on_click=lambda e: page.navigate("/login"),
                                            style=ft.ButtonStyle(color="#8B2525"))
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=13
                        )
                    )
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=15,
                expand=True
            )
        ]
    )
