# Ứng dụng quản lý thư viện

Ứng dụng desktop quản lý đầu sách, bản sao và quy trình mượn/trả. Dự án học tập được xây dựng bằng Python, CustomTkinter và SQLite.

## Chức năng

### Thủ thư

- Thêm, sửa và ẩn/hiện đầu sách; phân loại sách theo thể loại.
- Thêm bản sao vật lý và theo dõi số bản còn khả dụng.
- Lập phiếu mượn có ngày mượn và hạn trả; không cho mượn khi hết bản.
- Ghi nhận trả sách và xem lịch sử mượn.
- Xem danh sách phiếu chưa trả đã quá hạn.

### Độc giả

- Đăng nhập hoặc đăng ký tài khoản độc giả.
- Tìm sách theo tên/tác giả và lọc theo thể loại.
- Xem số bản sao đang còn sẵn.

## Công nghệ

- Python 3.10 trở lên
- CustomTkinter và Tkinter cho giao diện
- SQLite cho lưu trữ dữ liệu
- Pillow để tải ảnh/logo giao diện

## Cài đặt

1. Cài đặt Python 3.10 trở lên và Git.
2. Tải mã nguồn và di chuyển vào thư mục dự án:

```powershell
git clone https://github.com/NQT2507/Library-managment-program-Nhom3.git
cd Library-managment-program-Nhom3
```

3. Tạo môi trường ảo và kích hoạt:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

4. Cài đặt thư viện cần thiết:

```powershell
python -m pip install --upgrade pip
pip install customtkinter Pillow
```

5. Khởi chạy ứng dụng:

```powershell
python src/main.py
```

Lần chạy đầu tiên, ứng dụng tự tạo `database/library.db` cùng dữ liệu mẫu nếu cơ sở dữ liệu chưa tồn tại. Lưu ý: trên Windows, có thể cần cho phép chạy script để kích hoạt môi trường ảo bằng lệnh `Set-ExecutionPolicy -Scope Process RemoteSigned`.

## Tài khoản demo

| Tên đăng nhập | Mật khẩu | Vai trò |
|---|---|---|
| `admin` | `123456` | Thủ thư |
| `student` | `123456` | Độc giả |

Mật khẩu được băm bằng PBKDF2-SHA256 với salt ngẫu nhiên; không lưu mật khẩu dạng văn bản. Đây là tài khoản mẫu cho demo, không dùng mật khẩu mặc định cho hệ thống triển khai thực tế.

## Cơ sở dữ liệu

SQLite được lưu cục bộ tại `database\library.db`. Các bảng chính:

- `users`: tài khoản và vai trò.
- `categories`: thể loại sách.
- `books`: thông tin đầu sách.
- `book_copies`: từng bản sao cùng trạng thái khả dụng/đang mượn.
- `borrow_records`: lịch sử mượn, hạn trả và ngày trả thực tế.

Database mới có dữ liệu mẫu gồm 5 đầu sách, 10 bản sao và một phiếu mượn quá hạn để phục vụ trình diễn. Không xóa file database nếu cần giữ dữ liệu đã nhập.

## Kiểm thử

Chạy toàn bộ kiểm thử nghiệp vụ bằng:

```powershell
python -m unittest discover -s tests -v
```

Các test dùng database tạm, kiểm tra đăng nhập, đăng ký độc giả, dữ liệu demo, mượn/trả, ngăn mượn trùng và trạng thái bản sao. Chúng không thay đổi database đang dùng của ứng dụng.

## Kịch bản trình diễn gợi ý

1. Đăng nhập bằng `admin`, giới thiệu các chức năng thủ thư.
2. Thêm một đầu sách và một bản sao.
3. Đăng xuất, đăng nhập bằng `student`, tìm sách vừa thêm.
4. Đăng nhập lại bằng `admin`, lập phiếu mượn và chỉ ra số bản khả dụng giảm.
5. Ghi nhận trả sách, xác nhận số bản khả dụng được khôi phục.
6. Mở danh sách quá hạn và giải thích phiếu demo.

## Tài liệu và cấu trúc mã nguồn

- [03_Design.md](03_Design.md) / [03_Design.pdf](03_Design.pdf): use case, ERD, luồng nghiệp vụ và mô tả giao diện.
- [04_TestCases.md](04_TestCases.md): danh sách test case và kết quả mong đợi.
- `src\main.py`: khởi động ứng dụng và đăng nhập.
- `src\gui_librarian.py`, `src\gui_reader.py`: giao diện theo vai trò.
- `src\models.py`: khởi tạo database, xác thực và nghiệp vụ.
- `src\ui_theme.py`: màu sắc, kiểu giao diện và tải logo.
- `tests\test_models.py`: kiểm thử các nghiệp vụ dữ liệu.
- `assets\`: logo hiển thị trong ứng dụng.

## Ghi chú về AI

Cá nhân sử dụng trợ lý AI copilot để hỗ trợ rà soát cấu trúc mã nguồn, gợi ý bố cục giao diện Tkinter và chuẩn hóa tài liệu; sinh viên đã tự đọc hiểu, chạy kiểm thử thực tế và chịu trách nhiệm toàn bộ nội dung nộp.
