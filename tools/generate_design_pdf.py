from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

# Script hỗ trợ tạo tài liệu thiết kế PDF từ các nội dung được viết sẵn bên dưới.
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "03_Design.pdf"
FONT_PATH = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD_PATH = Path(r"C:\Windows\Fonts\arialbd.ttf")

# Đăng ký font Arial để PDF hiển thị được tiếng Việt.
pdfmetrics.registerFont(TTFont("Arial", str(FONT_PATH)))
pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONT_BOLD_PATH)))

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="VietnameseTitle",
    parent=styles["Title"],
    fontName="Arial-Bold",
    fontSize=20,
    alignment=TA_CENTER,
    leading=24,
))
styles.add(ParagraphStyle(
    name="VietnameseHeading",
    parent=styles["Heading1"],
    fontName="Arial-Bold",
    fontSize=14,
    leading=18,
    textColor=colors.HexColor("#2c3e50"),
))
styles.add(ParagraphStyle(
    name="VietnameseSubheading",
    parent=styles["Heading2"],
    fontName="Arial-Bold",
    fontSize=11,
    leading=14,
))
styles.add(ParagraphStyle(
    name="VietnameseBody",
    parent=styles["BodyText"],
    fontName="Arial",
    fontSize=9,
    leading=13,
))


def title(doc, text):
    """Thêm tiêu đề lớn và khoảng trống vào danh sách nội dung PDF."""
    doc.append(Paragraph(text, styles["VietnameseTitle"]))
    doc.append(Spacer(1, 0.5 * cm))


def heading(doc, text):
    """Thêm tiêu đề cho một phần chính."""
    doc.append(Spacer(1, 0.25 * cm))
    doc.append(Paragraph(text, styles["VietnameseHeading"]))


def subheading(doc, text):
    """Thêm tiêu đề nhỏ cho một mục con."""
    doc.append(Paragraph(text, styles["VietnameseSubheading"]))


def text(doc, value):
    """Thêm một đoạn văn bản thường vào tài liệu."""
    doc.append(Paragraph(value, styles["VietnameseBody"]))
    doc.append(Spacer(1, 0.12 * cm))


def bullet(doc, value):
    """Thêm một dòng danh sách có dấu đầu dòng."""
    text(doc, "&#8226; " + value)


def table(doc, rows, widths=None):
    """Chuyển dữ liệu dạng danh sách thành bảng có đường viền và màu nền."""
    converted = [
        [Paragraph(str(cell), styles["VietnameseBody"]) for cell in row]
        for row in rows
    ]
    data_table = Table(converted, colWidths=widths, repeatRows=1)
    data_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f9")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    doc.append(data_table)
    doc.append(Spacer(1, 0.25 * cm))


def flow_table(doc, steps):
    """Trình bày các bước nghiệp vụ theo thứ tự trong một bảng."""
    rows = [["Buoc", "Hanh dong"]]
    rows.extend([[str(i), step] for i, step in enumerate(steps, 1)])
    table(doc, rows, [1.2 * cm, 16 * cm])


# Mỗi lệnh tiếp theo thêm một thành phần vào tài liệu theo đúng thứ tự xuất hiện.
document = []
pdf = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=1.5 * cm,
    leftMargin=1.5 * cm,
    topMargin=1.5 * cm,
    bottomMargin=1.5 * cm,
)

title(document, "TAI LIEU THIET KE - DU AN QUAN LY THU VIEN")
text(document, "<b>Ma ho so:</b> 03_Design")
text(document, "<b>Mon hoc:</b> Lap trinh/CSDL")
text(document, "<b>Cong nghe:</b> Python, Tkinter, SQLite")
text(document, "<b>Vai tro:</b> Thu thu va doc gia")

heading(document, "1. Use Case tong quat")
text(document, "He thong co hai tac nhan: Thu thu va Doc gia.")
bullet(document, "Thu thu: dang nhap, quan ly sach va ban sao, lap phieu muon, tra sach, xem qua han.")
bullet(document, "Doc gia: dang nhap, tim kiem sach, loc theo the loai, xem so ban kha dung.")

subheading(document, "UC01 - Dang nhap va phan quyen")
text(document, "Nguoi dung nhap tai khoan va mat khau. He thong bam mat khau, kiem tra role va mo dashboard tuong ung.")

subheading(document, "UC02 - Quan ly dau sach")
text(document, "Thu thu them, sua, an/hien sach theo ISBN, ten, tac gia va the loai. ISBN phai duy nhat.")

subheading(document, "UC03 - Quan ly ban sao")
text(document, "Thu thu chon dau sach va them mot hoac nhieu ban sao. Ban sao moi co trang thai available.")

subheading(document, "UC04 - Tim kiem sach")
text(document, "Doc gia tim theo ten sach hoac tac gia va loc theo the loai. Sach an khong duoc hien.")

subheading(document, "UC05 - Lap phieu muon")
text(document, "Thu thu chon doc gia, dau sach va so ngay muon. He thong mo transaction, tim ban sao available, tao phiếu va doi trang thai thanh borrowed.")

subheading(document, "UC06 - Tra sach va xem qua han")
text(document, "Thu thu chon phiếu muon chua tra, ghi ngay tra va doi ban sao thanh available. Phieu qua han la phieu chua tra co due_date truoc ngay hien tai.")

PageBreak()

heading(document, "2. ERD - Thiet ke co so du lieu")
table(document, [
    ["Bang", "Khoa/thuoc tinh chinh", "Quan he"],
    ["users", "id PK, username UK, password_hash, role", "1-n voi borrow_records qua reader_id"],
    ["categories", "id PK, name UK", "1-n voi books"],
    ["books", "id PK, isbn UK, title, author, category_id FK, is_hidden", "1-n voi book_copies"],
    ["book_copies", "id PK, book_id FK, status", "available hoac borrowed"],
    ["borrow_records", "id PK, copy_id FK, reader_id FK, borrow_date, due_date, return_date", "Lien ket muon sach"],
])

subheading(document, "Quan he")
text(document, "USERS 1--N BORROW_RECORDS; CATEGORIES 1--N BOOKS; BOOKS 1--N BOOK_COPIES; BOOK_COPIES 1--N BORROW_RECORDS.")

subheading(document, "Rang buoc")
bullet(document, "username va ISBN phai duy nhat.")
bullet(document, "role chi nhan librarian hoac reader.")
bullet(document, "status cua ban sao chi nhan available hoac borrowed.")
bullet(document, "is_hidden chi nhan 0 hoac 1.")
bullet(document, "Bat foreign key va unique index chong hai phieu dang muon tren cung mot ban sao.")
bullet(document, "return_date rong khi sach dang duoc muon.")

heading(document, "3. Flowchart nghiep vu lap phieu muon")
flow_table(document, [
    "Thu thu mo tab Lap phieu muon.",
    "Chon doc gia, dau sach va so ngay muon.",
    "Kiem tra so ngay la so nguyen duong.",
    "Mo transaction va tim ban sao available.",
    "Neu khong co ban sao thi rollback va hien Het sach.",
    "Neu co ban sao thi tao BorrowRecord voi ngay muon va ngay han tra.",
    "Cap nhat trang thai ban sao thanh borrowed.",
    "Commit transaction va hien ma ban sao voi han tra.",
])

heading(document, "4. Flowchart nghiep vu tra sach")
flow_table(document, [
    "Thu thu chon mot phieu muon tren bang.",
    "He thong kiem tra phieu da co ngay tra hay chua.",
    "Neu da tra thi hien thong bao va khong thay doi du lieu.",
    "Neu chua tra thi mo transaction.",
    "Ghi ngay tra vao return_date.",
    "Cap nhat ban sao thanh available.",
    "Commit transaction va lam moi danh sach.",
])

PageBreak()

heading(document, "5. Mo ta giao dien")
subheading(document, "Man hinh dang nhap")
text(document, "Co hai truong tai khoan va mat khau, nut Dang Nhap va thong bao loi khi thong tin khong hop le.")

subheading(document, "Dashboard thu thu")
bullet(document, "Tab 1 - Quan ly sach va ban sao: form ISBN, ten sach, tac gia, the loai; bang danh sach sach.")
bullet(document, "Tab 2 - Lap phieu muon va tra sach: chon doc gia, dau sach, so ngay; bang lich su phieu.")
bullet(document, "Tab 3 - Thong ke qua han: danh sach phieu chua tra qua han kem so ngay tre.")

subheading(document, "Dashboard doc gia")
text(document, "Co truong tu khoa, bo loc the loai, bang sach hien thi ten, tac gia, the loai va so ban kha dung.")

heading(document, "6. Du lieu mau")
table(document, [
    ["Tai khoan", "Mat khau", "Vai tro"],
    ["admin", "123456", "Thu thu"],
    ["student", "123456", "Doc gia"],
])
text(document, "Du lieu demo gom cac dau sach o the loai IT, Van hoc, Kinh te va Ky nang song, kem cac ban sao va mot phieu qua han.")

heading(document, "7. Kich ban trinh chieu")
flow_table(document, [
    "Dang nhap bang tai khoan thu thu.",
    "Them mot dau sach moi va mot ban sao.",
    "Dang nhap bang tai khoan doc gia va tim sach.",
    "Tro lai tai khoan thu thu.",
    "Lap phieu muon cho sinh vien.",
    "Xem so ban con giam.",
    "Tra sach va xem so ban tang lai.",
    "Mo tab qua han va giai thich dieu kien qua han.",
])

heading(document, "8. Test cases thiet ke")
table(document, [
    ["Ma", "Input/Dieu kien", "Ket qua mong doi"],
    ["TC01", "Dang nhap sai mat khau", "Tu choi va hien loi"],
    ["TC02", "Them sach truong thieu", "Hien canh bao"],
    ["TC03", "Them ISBN trung", "Hien loi ISBN ton tai"],
    ["TC04", "Muon sach con ban sao", "Tao phieu va doi borrowed"],
    ["TC05", "Muon sach het ban sao", "Hien Het sach"],
    ["TC06", "Tra sach", "Ghi return_date va doi available"],
    ["TC07", "Phieu qua han", "Hien trong danh sach qua han"],
    ["TC08", "Tim sach theo the loai", "Chi hien sach phu hop va khong bi an"],
])

# Ghi toàn bộ tiêu đề, đoạn văn và bảng vào file PDF đầu ra.
pdf.build(document)
print(OUTPUT)
