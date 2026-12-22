import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import customtkinter as ctk
import models
from ui_theme import COLORS, FONTS, load_logo

# Màn hình tra cứu chỉ đọc dành cho độc giả.
class ReaderDashboard(ctk.CTkFrame):
    """Bảng tra cứu sách và số lượng bản sao dành cho độc giả."""

    def __init__(self, parent, controller, role=""):
        """Tạo giao diện tra cứu, bộ lọc, bảng sách và số liệu tổng quan."""
        super().__init__(parent, fg_color=COLORS["background"], corner_radius=0)
        self.controller = controller
        self.role = role

        self.categories = models.get_categories()
        self.cat_options = ["Tất cả thể loại"] + [name for _, name in self.categories]

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self, width=220, fg_color=COLORS["navy"], corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar_logo = load_logo("logo_library.png", (176, 32))
        logo_panel = ctk.CTkFrame(sidebar, width=188, height=48, fg_color="#ffffff", corner_radius=8)
        logo_panel.pack(padx=16, pady=(22, 16))
        logo_panel.pack_propagate(False)
        ctk.CTkLabel(logo_panel, text="", image=self.sidebar_logo).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(sidebar, text="TRA CỨU SÁCH", font=("Segoe UI", 9, "bold"),
                     text_color="#9fb2c3").pack(padx=24, pady=(0, 24), anchor="w")
        ctk.CTkLabel(sidebar, text="ĐỘC GIẢ", width=80, height=28, corner_radius=14,
                     fg_color="#31516d", text_color="#ffffff",
                     font=("Segoe UI", 9, "bold")).pack(padx=24, pady=(0, 24), anchor="w")
        ctk.CTkButton(sidebar, text="Đăng xuất", width=172, height=40, corner_radius=8,
                      fg_color="#ffffff", hover_color="#e9eef4",
                      text_color=COLORS["danger"],
                      command=self.logout).pack(side="bottom", padx=24, pady=24)

        content = ctk.CTkFrame(self, fg_color=COLORS["background"], corner_radius=0)
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(3, weight=1)
        ctk.CTkLabel(content, text="Tra cứu sách", font=("Segoe UI", 22, "bold"),
                     text_color=COLORS["navy"]).grid(row=0, column=0, sticky="w", padx=24, pady=(22, 12))

        stats = ctk.CTkFrame(content, fg_color="transparent")
        stats.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 16))
        stats.grid_columnconfigure((0, 1, 2), weight=1, uniform="reader_stats")

        conn = sqlite3.connect(models.DB_PATH)
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM books WHERE is_hidden=0")
            visible_books = cursor.fetchone()[0]
            cursor.execute("""
                SELECT COUNT(*) FROM book_copies bc
                JOIN books b ON b.id=bc.book_id
                WHERE b.is_hidden=0 AND bc.status='available'
            """)
            available_copies = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM categories")
            category_count = cursor.fetchone()[0]
        finally:
            conn.close()

        for index, (label, value, accent) in enumerate([
            ("Đầu sách", visible_books, COLORS["primary"]),
            ("Bản sao khả dụng", available_copies, COLORS["success"]),
            ("Thể loại", category_count, COLORS["warning"]),
        ]):
            card = ctk.CTkFrame(stats, height=82, fg_color=COLORS["surface"], corner_radius=12,
                                border_width=1, border_color=COLORS["border"])
            card.grid(row=0, column=index, sticky="ew", padx=(0 if index == 0 else 8, 8 if index < 2 else 0), ipady=6)
            ctk.CTkFrame(card, width=5, fg_color=accent, corner_radius=3).place(x=14, y=16, relheight=0.55)
            ctk.CTkLabel(card, text=str(value), font=("Segoe UI", 22, "bold"),
                         text_color=COLORS["navy"]).place(x=34, y=12)
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 10),
                         text_color=COLORS["muted"]).place(x=34, y=48)

        search_frame = tk.Frame(content, bg=COLORS["surface"], highlightbackground=COLORS["border"], highlightthickness=1)
        search_frame.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 18))

        tk.Label(search_frame, text="Từ khóa", bg=COLORS["surface"], fg=COLORS["text"],
                 font=FONTS["body_bold"]).grid(row=0, column=0, padx=(16, 8), pady=14, sticky="w")
        self.ent_keyword = tk.Entry(search_frame, width=34, font=FONTS["body"], relief="solid", bd=1,
                                    bg=COLORS["surface_alt"])
        self.ent_keyword.grid(row=0, column=1, padx=(0, 18), pady=14)

        tk.Label(search_frame, text="Thể loại", bg=COLORS["surface"], fg=COLORS["text"],
                 font=FONTS["body_bold"]).grid(row=0, column=2, padx=(0, 8), pady=14, sticky="w")
        self.cb_filter_cat = ttk.Combobox(search_frame, values=self.cat_options, width=24, state="readonly", font=FONTS["body"])
        self.cb_filter_cat.current(0)
        self.cb_filter_cat.grid(row=0, column=3, padx=(0, 18), pady=14)

        tk.Button(search_frame, text="Tìm kiếm", bg=COLORS["primary"], fg="#ffffff",
                  activebackground=COLORS["primary_dark"], activeforeground="#ffffff",
                  font=FONTS["body_bold"], relief="flat", cursor="hand2",
                  command=self.search_books).grid(row=0, column=4, padx=(0, 16), pady=14, ipadx=18, ipady=6)

        columns = ("ID", "ISBN", "Tên sách", "Tác giả", "Thể loại", "Số bản còn sẵn")
        table_card = tk.Frame(content, bg=COLORS["surface"], highlightbackground=COLORS["border"], highlightthickness=1)
        table_card.grid(row=3, column=0, sticky="nsew", padx=24, pady=(0, 24))
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=16)

        widths = [50, 100, 260, 160, 140, 110]
        for col, w in zip(columns, widths):
            self.tree.heading(col, text=col)
            anchor = "center" if col in ("ID", "ISBN", "Số bản còn sẵn") else "w"
            self.tree.column(col, width=w, anchor=anchor)

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.search_books()

    def search_books(self):
        """Tìm sách theo tên/tác giả và thể loại, không hiển thị sách bị ẩn."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        keyword = f"%{self.ent_keyword.get().strip()}%"
        selected_cat = self.cb_filter_cat.get()

        conn = sqlite3.connect(models.DB_PATH)
        cursor = conn.cursor()
        try:
            query = """
                SELECT b.id, b.isbn, b.title, b.author, c.name,
                       (SELECT COUNT(*) FROM book_copies WHERE book_id = b.id AND status = 'available')
                FROM books b
                LEFT JOIN categories c ON b.category_id = c.id
                WHERE b.is_hidden = 0 AND (b.title LIKE ? OR b.author LIKE ?)
            """
            params = [keyword, keyword]

            if selected_cat != "Tất cả thể loại":
                query += " AND c.name = ?"
                params.append(selected_cat)

            cursor.execute(query, params)
            for row in cursor.fetchall():
                cat_name = row[4] if row[4] else "Chưa phân loại"
                avail_text = f"{row[5]} cuốn" if row[5] > 0 else "Hết sách"
                self.tree.insert("", "end", values=(row[0], row[1], row[2], row[3], cat_name, avail_text))
        finally:
            conn.close()

    def logout(self):
        """Hỏi xác nhận rồi quay lại form đăng nhập."""
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn đăng xuất không?"):
            self.destroy()
            self.controller.show_login_screen()
