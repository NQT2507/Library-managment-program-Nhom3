import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
import models
from gui_librarian import LibrarianDashboard
from gui_reader import ReaderDashboard
from ui_theme import COLORS, FONTS, configure_styles, load_logo

# Lớp điều phối giữ cửa sổ chính và chuyển giữa màn hình đăng nhập/dashboard.
class AppController(ctk.CTk):
    """Cửa sổ gốc chịu trách nhiệm chuyển đổi các màn hình của ứng dụng."""

    def __init__(self):
        """Khởi tạo cửa sổ, cơ sở dữ liệu và màn hình đăng nhập đầu tiên."""
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.title("Hệ Thống Quản Lý Thư Viện")
        self.geometry("1180x720")
        self.minsize(980, 620)
        self.configure(fg_color=COLORS["background"])
        configure_styles(self)
        self.eval('tk::PlaceWindow . center')
        
        models.init_db()
        
        self.container = ctk.CTkFrame(self, fg_color=COLORS["background"], corner_radius=0)
        self.container.pack(fill="both", expand=True)
        
        self.current_frame = None
        self.show_login_screen()

    def show_login_screen(self):
        """Đóng màn hình hiện tại rồi hiển thị lại form đăng nhập."""
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = LoginFrame(self.container, self)
        self.current_frame.pack(fill="both", expand=True)
        
    def show_librarian_dashboard(self, role="librarian"):
        """Chuyển sang màn hình chỉ dành cho thủ thư."""
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = LibrarianDashboard(self.container, self, role)
        self.current_frame.pack(fill="both", expand=True)

    def show_reader_dashboard(self, role="reader"):
        """Chuyển sang màn hình tra cứu dành cho độc giả."""
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = ReaderDashboard(self.container, self, role)
        self.current_frame.pack(fill="both", expand=True)


class LoginFrame(ctk.CTkFrame):
    """Màn hình nhập thông tin và đăng ký tài khoản độc giả."""

    def __init__(self, parent, controller):
        """Dựng giao diện đăng nhập và nút mở form đăng ký độc giả."""
        super().__init__(parent, fg_color=COLORS["background"], corner_radius=0)
        self.controller = controller
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        brand = ctk.CTkFrame(self, width=320, fg_color=COLORS["navy"], corner_radius=0)
        brand.grid(row=0, column=0, sticky="ns")
        brand.grid_rowconfigure(0, weight=1)
        brand.grid_columnconfigure(0, weight=1)

        brand_content = ctk.CTkFrame(brand, fg_color="transparent")
        brand_content.grid(row=0, column=0)
        ctk.CTkFrame(brand_content, width=46, height=46, fg_color=COLORS["primary"], corner_radius=23).pack(pady=(0, 18))
        ctk.CTkLabel(
            brand_content,
            text="LIBRARY",
            font=("Segoe UI", 24, "bold"),
            text_color="#ffffff",
        ).pack(pady=(0, 12))
        ctk.CTkLabel(
            brand_content,
            text="QUẢN LÝ THƯ VIỆN",
            font=("Segoe UI", 13, "bold"),
            text_color="#b8c8d8",
        ).pack(pady=(0, 24))
        ctk.CTkFrame(brand_content, width=54, height=4, fg_color=COLORS["primary"], corner_radius=2).pack()

        card = ctk.CTkFrame(
            self,
            fg_color=COLORS["surface"],
            corner_radius=0,
        )
        card.grid(row=0, column=1, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)

        form = ctk.CTkFrame(card, width=390, fg_color="transparent")
        form.grid(row=0, column=0)

        self.school_logo = load_logo("logo_school.png", (303, 54))
        ctk.CTkLabel(form, text="", image=self.school_logo).pack(anchor="w", pady=(0, 26))
        ctk.CTkLabel(form, text="Chào mừng trở lại", font=("Segoe UI", 13),
                     text_color=COLORS["muted"]).pack(anchor="w")
        ctk.CTkLabel(form, text="Đăng nhập hệ thống", font=("Segoe UI", 26, "bold"),
                     text_color=COLORS["navy"]).pack(anchor="w", pady=(4, 34))

        ctk.CTkLabel(form, text="Tài khoản", font=("Segoe UI", 11, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 7))
        self.ent_user = ctk.CTkEntry(
            form,
            width=390,
            height=48,
            corner_radius=10,
            border_width=1,
            fg_color=COLORS["surface_alt"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            placeholder_text="Nhập tài khoản",
        )
        self.ent_user.pack(pady=(0, 18))
        self.ent_user.insert(0, "admin")

        ctk.CTkLabel(form, text="Mật khẩu", font=("Segoe UI", 11, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 7))
        self.ent_pass = ctk.CTkEntry(
            form,
            width=390,
            height=48,
            corner_radius=10,
            border_width=1,
            fg_color=COLORS["surface_alt"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            placeholder_text="Nhập mật khẩu",
            show="*",
        )
        self.ent_pass.pack(pady=(0, 24))
        self.ent_pass.insert(0, "123456")

        ctk.CTkButton(
            form,
            text="Đăng nhập",
            width=390,
            height=48,
            corner_radius=10,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_dark"],
            font=("Segoe UI", 12, "bold"),
            command=self.handle_login,
        ).pack()

        ctk.CTkButton(
            form,
            text="Tạo tài khoản độc giả",
            width=390,
            height=42,
            corner_radius=10,
            fg_color="transparent",
            hover_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            text_color=COLORS["primary"],
            font=("Segoe UI", 11, "bold"),
            command=self.open_register,
        ).pack(pady=(10, 0))

        ctk.CTkFrame(form, width=390, height=1, fg_color=COLORS["border"], corner_radius=0).pack(pady=(24, 16))
        ctk.CTkLabel(
            form,
            text="Thủ thư: admin / 123456     Độc giả: student / 123456",
            font=("Segoe UI", 9),
            text_color=COLORS["muted"],
        ).pack()

    def open_register(self):
        """Mở cửa sổ phụ để tạo tài khoản độc giả mới."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Đăng ký tài khoản")
        dialog.geometry("420x520")
        dialog.resizable(False, False)
        dialog.transient(self.controller)
        dialog.grab_set()
        dialog.configure(fg_color=COLORS["surface"])

        panel = ctk.CTkFrame(dialog, fg_color="transparent")
        panel.pack(fill="both", expand=True, padx=34, pady=30)

        ctk.CTkLabel(panel, text="Tạo tài khoản", font=("Segoe UI", 22, "bold"),
                     text_color=COLORS["navy"]).pack(anchor="w")
        ctk.CTkLabel(panel, text="Tài khoản mới sẽ có quyền độc giả",
                     font=("Segoe UI", 10), text_color=COLORS["muted"]).pack(anchor="w", pady=(4, 24))

        ctk.CTkLabel(panel, text="Tài khoản", font=("Segoe UI", 10, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 6))
        ent_username = ctk.CTkEntry(panel, height=44, corner_radius=8, border_width=1,
                                    fg_color=COLORS["surface_alt"], border_color=COLORS["border"])
        ent_username.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(panel, text="Mật khẩu", font=("Segoe UI", 10, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 6))
        ent_password = ctk.CTkEntry(panel, height=44, corner_radius=8, border_width=1,
                                    fg_color=COLORS["surface_alt"], border_color=COLORS["border"], show="*")
        ent_password.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(panel, text="Xác nhận mật khẩu", font=("Segoe UI", 10, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 6))
        ent_confirm = ctk.CTkEntry(panel, height=44, corner_radius=8, border_width=1,
                                   fg_color=COLORS["surface_alt"], border_color=COLORS["border"], show="*")
        ent_confirm.pack(fill="x", pady=(0, 20))

        def submit_registration():
            """Kiểm tra mật khẩu xác nhận trước khi gửi dữ liệu đăng ký."""
            username = ent_username.get().strip()
            password = ent_password.get()
            confirm = ent_confirm.get()

            if password != confirm:
                messagebox.showerror("Lỗi", "Mật khẩu xác nhận không khớp!", parent=dialog)
                return

            try:
                models.register_reader(username, password)
            except ValueError as exc:
                messagebox.showerror("Không thể đăng ký", str(exc), parent=dialog)
                return

            messagebox.showinfo("Thành công", "Đăng ký tài khoản độc giả thành công!", parent=dialog)
            dialog.destroy()

        ctk.CTkButton(panel, text="Tạo tài khoản", height=46, corner_radius=8,
                      fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
                      font=("Segoe UI", 12, "bold"),
                      command=submit_registration).pack(fill="x")

        ctk.CTkButton(panel, text="Quay lại đăng nhập", height=38, corner_radius=8,
                      fg_color="transparent", hover_color=COLORS["surface_alt"],
                      text_color=COLORS["muted"], command=dialog.destroy).pack(fill="x", pady=(8, 0))

    def handle_login(self):
        """Đọc thông tin trên form, xác thực và mở đúng dashboard theo vai trò."""
        user = self.ent_user.get().strip()
        pwd = self.ent_pass.get().strip()
        
        role = models.verify_login(user, pwd)
        if role == 'librarian':
            self.controller.show_librarian_dashboard(role)
        elif role == 'reader':
            self.controller.show_reader_dashboard(role)
        else:
            messagebox.showerror("Lỗi", "Sai tài khoản hoặc mật khẩu!")

if __name__ == "__main__":
    # Chỉ chạy vòng lặp giao diện khi file này được khởi chạy trực tiếp.
    app = AppController()
    app.mainloop()
