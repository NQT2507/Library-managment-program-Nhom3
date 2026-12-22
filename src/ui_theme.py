import os

import customtkinter as ctk
from PIL import Image
from tkinter import ttk


# Thư mục gốc dùng để tìm ảnh trong assets bất kể cách chạy chương trình.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Các màu tập trung tại đây để toàn bộ màn hình có cùng phong cách.
COLORS = {
    "background": "#eef3f8",
    "surface": "#ffffff",
    "surface_alt": "#f8fafc",
    "navy": "#17324d",
    "navy_dark": "#10263a",
    "primary": "#2563eb",
    "primary_dark": "#1d4ed8",
    "success": "#16866d",
    "warning": "#d97706",
    "danger": "#dc2626",
    "text": "#1f2937",
    "muted": "#64748b",
    "border": "#dbe3ec",
}


def load_logo(filename, size):
    """Mở ảnh trong assets và tạo ảnh có kích thước phù hợp với giao diện."""
    image_path = os.path.join(PROJECT_ROOT, "assets", filename)
    return ctk.CTkImage(
        light_image=Image.open(image_path),
        dark_image=Image.open(image_path),
        size=size,
    )


FONTS = {
    "title": ("Segoe UI", 22, "bold"),
    "subtitle": ("Segoe UI", 11),
    "heading": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 10),
    "body_bold": ("Segoe UI", 10, "bold"),
}


def configure_styles(root):
    """Thiết lập kiểu chữ, màu sắc và khoảng cách cho các widget ttk."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        # Nếu hệ điều hành không hỗ trợ theme này thì giữ theme mặc định.
        pass

    style.configure(
        "TFrame",
        background=COLORS["background"],
    )
    style.configure(
        "Surface.TFrame",
        background=COLORS["surface"],
    )
    style.configure(
        "Card.TFrame",
        background=COLORS["surface"],
        borderwidth=1,
        relief="solid",
    )
    style.configure(
        "TLabelframe",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        borderwidth=1,
        relief="solid",
        padding=12,
    )
    style.configure(
        "TLabelframe.Label",
        background=COLORS["surface"],
        foreground=COLORS["navy"],
        font=FONTS["body_bold"],
    )
    style.configure(
        "TLabel",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        font=FONTS["body"],
    )
    style.configure(
        "TEntry",
        fieldbackground=COLORS["surface_alt"],
        foreground=COLORS["text"],
        borderwidth=1,
        padding=8,
        relief="solid",
    )
    style.configure(
        "TCombobox",
        fieldbackground=COLORS["surface_alt"],
        foreground=COLORS["text"],
        borderwidth=1,
        padding=6,
        relief="solid",
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", COLORS["surface_alt"])],
    )
    style.configure(
        "TNotebook",
        background=COLORS["background"],
        borderwidth=0,
        tabmargins=(12, 8, 12, 0),
    )
    style.configure(
        "TNotebook.Tab",
        background=COLORS["surface"],
        foreground=COLORS["muted"],
        padding=(18, 10),
        font=FONTS["body_bold"],
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLORS["primary"])],
        foreground=[("selected", "#ffffff")],
        expand=[("selected", (1, 1, 1, 0))],
    )
    style.configure(
        "Treeview",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        fieldbackground=COLORS["surface"],
        borderwidth=0,
        rowheight=34,
        font=FONTS["body"],
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["navy"],
        foreground="#ffffff",
        borderwidth=0,
        relief="flat",
        padding=(8, 8),
        font=("Segoe UI", 9, "bold"),
    )
    style.map(
        "Treeview",
        background=[("selected", "#dbeafe")],
        foreground=[("selected", COLORS["navy_dark"])],
    )
