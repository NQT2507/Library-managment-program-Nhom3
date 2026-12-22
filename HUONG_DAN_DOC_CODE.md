# Hướng dẫn đọc mã nguồn cho người mới bắt đầu

Tài liệu này giải thích mã Python trong `src/`, `tests/` và công cụ tạo tài liệu thiết kế bằng ngôn ngữ đơn giản. Các file mã cũng có chú thích/docstring tiếng Việt tại những lớp, hàm và phần xử lý chính. Chú thích chỉ giải thích; chúng không làm thay đổi cách chương trình chạy.

## 1. Chạy chương trình và chạy kiểm thử

Mở terminal ở thư mục dự án:

```powershell
python src/main.py
python -m unittest discover -s tests -v
```

- Lệnh đầu mở ứng dụng thư viện.
- Lệnh thứ hai tự chạy các tình huống kiểm tra nghiệp vụ. `-v` giúp hiện tên từng phép kiểm tra.
- Tài khoản demo: `admin / 123456` (thủ thư), `student / 123456` (độc giả).

## 2. Một số ký hiệu Python thường gặp

| Cú pháp | Diễn giải đơn giản |
|---|---|
| `import ...` | Nạp thư viện hoặc file mã khác để dùng chức năng của chúng. |
| `name = value` | Lưu một giá trị vào một tên để dùng lại. |
| `def ten_ham(...):` | Khai báo một nhóm lệnh có tên; nhóm lệnh chỉ chạy khi được gọi. |
| `class TenLop(...):` | Tạo một loại đối tượng có dữ liệu và hành động. |
| `self` | Đối tượng hiện tại; dùng để lưu/đọc dữ liệu của màn hình đó. |
| `if / elif / else` | Chọn nhánh lệnh dựa vào điều kiện đúng hoặc sai. |
| `for x in danh_sach` | Lặp lại một nhóm lệnh cho từng phần tử. |
| `try / finally` | Chạy lệnh dọn dẹp trong `finally` kể cả khi phần trên gặp lỗi. |
| `return` | Kết thúc hàm và gửi kết quả về nơi gọi hàm. |
| `None` | Không có giá trị/kết quả. |
| `?` trong câu SQL | Chỗ trống để truyền dữ liệu an toàn, tránh ghép dữ liệu người dùng vào câu lệnh SQL. |
| `# ...` | Chú thích cho người đọc; Python bỏ qua phần này khi chạy. |
| `""" ... """` ngay trong hàm | Docstring: mô tả mục đích của hàm/lớp. |

## 3. Luồng chạy tổng thể

1. `src/main.py` tạo cửa sổ ứng dụng.
2. Khi khởi động, ứng dụng gọi `models.init_db()` để chuẩn bị các bảng và dữ liệu mẫu.
3. Người dùng nhập tài khoản/mật khẩu. `models.verify_login()` kiểm tra thông tin trong SQLite.
4. Vai trò `librarian` mở màn hình thủ thư; vai trò `reader` mở màn hình độc giả.
5. Màn hình hiển thị dữ liệu và gọi các hàm trong `models.py` khi cần thao tác nghiệp vụ.
6. `tests/test_models.py` kiểm tra các hàm dữ liệu bằng database tạm, không dùng database thật của ứng dụng.

## 4. Giải thích từng file ứng dụng

### `src/main.py` — Cửa sổ chính và đăng nhập

- Các dòng `import` nạp Tkinter/CustomTkinter để vẽ cửa sổ, `messagebox` để hiện hộp thoại, và các module màn hình/dữ liệu của dự án.
- `AppController` là cửa sổ chính. `__init__` đặt giao diện, gọi khởi tạo database rồi hiển thị form đăng nhập.
- `show_login_screen`, `show_librarian_dashboard`, `show_reader_dashboard` lần lượt thay nội dung cửa sổ bằng form đăng nhập, màn hình thủ thư hoặc màn hình độc giả.
- `LoginFrame.__init__` tạo các khung, nhãn, ô nhập và nút. Những thuộc tính dạng `self.ent_user` là các ô mà hàm khác cần đọc.
- `open_register` tạo cửa sổ đăng ký phụ. Hàm `submit_registration` nằm bên trong để lấy dữ liệu của ba ô nhập, so sánh mật khẩu xác nhận và gọi `models.register_reader`.
- `handle_login` lấy username/password, gọi hàm xác thực và chuyển dashboard theo vai trò. Nếu không đúng, ứng dụng báo lỗi.
- Khối `if __name__ == "__main__":` chỉ chạy khi file được mở trực tiếp. Nó tạo ứng dụng và chạy vòng lặp chờ thao tác chuột/bàn phím.
- Các lệnh `.pack(...)`/`.grid(...)` đặt widget lên cửa sổ; `text` là chữ hiển thị; `command=...` cho biết hàm nào chạy sau khi bấm nút.

### `src/models.py` — Dữ liệu, xác thực và nghiệp vụ

- Phần đầu file nhập SQLite, thư viện băm mật khẩu, xử lý đường dẫn và ngày giờ.
- `BASE_DIR`, `DB_DIR`, `DB_PATH` lần lượt xác định thư mục dự án, thư mục database và file `library.db`.
- `hash_password(password)` tạo salt ngẫu nhiên, chạy PBKDF2-SHA256 và trả về chuỗi băm để lưu thay mật khẩu thô.
- `verify_password(password, password_hash)` kiểm tra mật khẩu mới hoặc hash SHA-256 cũ. `compare_digest` so sánh an toàn hơn phép so sánh chuỗi thông thường.
- `create_connection()` mở database và bật kiểm tra khóa ngoại cho kết nối vừa tạo.
- `init_db()` tạo các bảng:
  - `users`: tài khoản và vai trò.
  - `categories`: thể loại.
  - `books`: thông tin đầu sách.
  - `book_copies`: từng bản sao vật lý, trạng thái còn/mượn.
  - `borrow_records`: lịch sử mượn/trả.
- Các câu `CREATE INDEX` tạo chỉ mục để tìm kiếm/kiểm tra dữ liệu nhanh hơn. Chỉ mục duy nhất cho phiếu chưa trả đảm bảo một bản sao không được có nhiều lượt mượn đang hoạt động.
- Các lệnh `SELECT` kiểm tra tài khoản mẫu/dữ liệu đã tồn tại chưa; `INSERT` chỉ thêm dữ liệu thiếu. `commit()` lưu thay đổi vào file database.
- `seed_demo_data(cursor)` thêm sách, bản sao và phiếu quá hạn cho lần chạy đầu.
- `verify_login(username, password)` tìm hash theo username, xác minh mật khẩu rồi trả về vai trò hoặc `None`.
- `register_reader(username, password)` kiểm tra tài khoản/mật khẩu, tạo người dùng quyền độc giả và chuyển lỗi username trùng thành thông báo dễ hiểu.
- `create_borrow_record(reader_id, book_id, days)` mở transaction, tìm một bản sao `available`, tạo phiếu, đổi bản sao sang `borrowed`, rồi `commit`. Nếu có lỗi, `rollback()` hoàn tác để tránh dữ liệu chỉ được cập nhật một nửa.
- `return_borrow_record(record_id)` tìm phiếu chưa trả, ghi ngày trả và đổi bản sao lại thành `available`; cũng dùng transaction và rollback.
- `get_categories()` đọc danh sách thể loại để giao diện đưa vào hộp chọn.

### `src/gui_librarian.py` — Màn hình thủ thư

- `LibrarianDashboard.__init__` dựng thanh bên, thẻ số liệu và ba tab: quản lý sách, mượn/trả, quá hạn.
- `on_tab_changed` nhận sự kiện đổi tab và gọi hàm nạp dữ liệu phù hợp.
- `setup_books_tab` dựng form ISBN/tên/tác giả/thể loại, các nút thao tác và bảng đầu sách.
- `load_books_data` truy vấn sách, thể loại và số lượng bản sao; sau đó chèn từng kết quả vào bảng giao diện.
- `on_book_select` đọc dòng được chọn và chép nội dung vào form.
- `add_book` lấy dữ liệu form, kiểm tra ô bắt buộc, chèn sách mới và thông báo nếu ISBN trùng.
- `edit_book` yêu cầu chọn một sách trước, kiểm tra dữ liệu rồi cập nhật thông tin sách.
- `toggle_hidden` đảo trạng thái ẩn/hiện để sách ẩn không xuất hiện ở màn hình độc giả.
- `add_copies` hỏi số bản cần nhập, tạo từng bản sao ở trạng thái `available`.
- `clear_book_form` xóa nội dung form và mã sách đang chọn.
- `setup_borrow_tab` tạo danh sách chọn độc giả/sách, số ngày, nút xác nhận mượn và bảng lịch sử.
- `refresh_borrow_combos` truy vấn người dùng vai trò reader và sách chưa ẩn, rồi đưa chúng vào combobox.
- `create_borrow_record` kiểm tra đã chọn độc giả/sách và số ngày hợp lệ, sau đó gọi nghiệp vụ trong `models.py`.
- `load_borrow_records` đọc phiếu và xác định trạng thái hiển thị: đã trả, quá hạn hoặc đang mượn.
- `return_book` yêu cầu chọn phiếu và xác nhận trước khi trả.
- `setup_overdue_tab` tạo bảng theo dõi phiếu quá hạn.
- `load_overdue_records` lấy các phiếu chưa trả có hạn trả trước hôm nay rồi tính số ngày trễ.
- `logout` hỏi xác nhận trước khi quay lại đăng nhập.
- Các `Treeview` là bảng dữ liệu; `heading` đặt tên cột; `column` căn chỉnh/kích thước; `insert` thêm dòng.
- Các câu SQL dạng nhiều dòng chỉ định dữ liệu cần đọc. `JOIN` ghép thông tin từ các bảng có liên quan; `WHERE` lọc dòng phù hợp.

### `src/gui_reader.py` — Màn hình độc giả

- `ReaderDashboard.__init__` lấy thể loại và dựng sidebar, các thẻ thống kê, bộ lọc tìm kiếm và bảng sách.
- Các truy vấn thống kê đếm số đầu sách hiện, số bản còn sẵn và số thể loại; `try/finally` đảm bảo database được đóng.
- `search_books` xóa kết quả cũ, lấy từ khóa/thể loại mới, tìm tiêu đề hoặc tác giả bằng `LIKE`, lọc thể loại nếu được chọn và bỏ sách ẩn.
- `%` quanh từ khóa trong `LIKE` có nghĩa là cụm từ có thể xuất hiện ở bất kỳ vị trí nào.
- `logout` yêu cầu xác nhận rồi trả người dùng về màn hình đăng nhập.

### `src/ui_theme.py` — Màu sắc và kiểu giao diện chung

- `PROJECT_ROOT` giúp tìm thư mục `assets` dù chương trình được chạy từ terminal ở nơi khác.
- `COLORS` chứa bảng màu dùng chung; `FONTS` chứa kiểu chữ/kích thước dùng chung.
- `load_logo(filename, size)` ghép đường dẫn đến ảnh trong `assets`, mở ảnh và tạo ảnh có kích thước phù hợp.
- `configure_styles(root)` chỉnh giao diện các widget `ttk` như bảng, tab, nhãn và ô chọn.
- `style.configure` đặt kiểu mặc định; `style.map` đặt kiểu thay đổi theo trạng thái, ví dụ tab đang được chọn.

## 5. Giải thích file kiểm thử

### `tests/test_models.py`

- Các import đầu file nạp thư viện kiểm thử, SQLite, thư mục tạm và module `models`.
- `sys.path.insert(...)` cho phép test tìm thấy `src/models.py`.
- `LibraryModelsTest` gom các phép kiểm tra liên quan đến lớp dữ liệu.
- `setUp` tạo database tạm mới trước mỗi test, tránh sửa `database/library.db`.
- `tearDown` xóa database tạm sau test.
- `connection` mở kết nối test và bật foreign key.
- Mỗi hàm có tên bắt đầu bằng `test_` là một phép kiểm tra:
  - kiểm tra tài khoản/role;
  - kiểm tra database tự sửa hash mẫu bị lỗi;
  - đăng ký reader và chặn tài khoản trùng;
  - kiểm tra giới hạn username/password;
  - xác nhận sách/bản sao/phiếu quá hạn demo được tạo;
  - mượn sách, đổi trạng thái và ngăn mượn trùng;
  - trả sách và kiểm tra trạng thái;
  - xác nhận số lượng bản còn sẵn không âm.
- `assertEqual`, `assertIsNone`, `assertRaises`, `assertGreaterEqual` là những khẳng định. Nếu điều kiện không đúng, test báo thất bại.
- Phần `if __name__ == "__main__":` cho phép chạy trực tiếp file test; thông thường dùng lệnh unittest ở đầu tài liệu.

## 6. Giải thích các công cụ tạo tài liệu

### `tools/generate_design_pdf.py`

- Khai báo file đầu ra và đường dẫn font Arial trên Windows.
- Đăng ký font giúp PDF vẽ được tiếng Việt.
- Các hàm `title`, `heading`, `subheading`, `text`, `bullet` thêm các loại đoạn nội dung vào danh sách tài liệu.
- `table` đổi danh sách hàng/cột thành bảng có đường viền, màu nền và căn trên.
- `flow_table` biến danh sách bước nghiệp vụ thành bảng có số thứ tự.
- Các lệnh tiếp theo tạo nội dung use case, ERD, flowchart, mô tả màn hình, demo và test cases theo thứ tự.
- `pdf.build(document)` dựng và ghi file PDF.

## 7. Cách đọc khi mới học

1. Bắt đầu từ `main.py`, đọc luồng đăng nhập đến khi mở dashboard.
2. Chọn một nút trên giao diện và tìm `command=...` để biết nút gọi hàm nào.
3. Từ hàm giao diện đó, xem hàm tương ứng trong `models.py` để hiểu dữ liệu được lưu như thế nào.
4. Đọc câu SQL từ phần `SELECT/INSERT/UPDATE`, sau đó đối chiếu tên cột trong `init_db()`.
5. Chạy test gần nghiệp vụ đó và đọc các lệnh `assert...` để thấy kết quả mong đợi.

Ví dụ: nút xác nhận mượn gọi `create_borrow_record` trong giao diện thủ thư; hàm này gọi `models.create_borrow_record`; module dữ liệu tìm bản sao còn sẵn, thêm phiếu rồi cập nhật trạng thái bản sao.
