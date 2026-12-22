import sqlite3
import hashlib
import os
import secrets
from datetime import datetime, timedelta

# Tìm thư mục dự án dựa trên vị trí file này để đường dẫn DB không phụ thuộc
# thư mục terminal đang mở.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "database")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "library.db")

def hash_password(password):
    """Biến mật khẩu thành chuỗi băm có salt ngẫu nhiên để lưu vào CSDL."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"pbkdf2_sha256${salt}${digest.hex()}"

def verify_password(password, password_hash):
    """So sánh mật khẩu nhập vào với dạng băm mới hoặc SHA-256 cũ."""
    if password_hash.startswith("pbkdf2_sha256$"):
        _, salt, expected = password_hash.split("$", 2)
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100_000,
        ).hex()
        return secrets.compare_digest(actual, expected)

    legacy_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return secrets.compare_digest(legacy_hash, password_hash)

def create_connection():
    """Mở kết nối SQLite và bật kiểm tra khóa ngoại cho kết nối đó."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Tạo bảng, chỉ mục, tài khoản mẫu và dữ liệu mẫu nếu chưa có."""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('librarian', 'reader'))
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isbn TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        category_id INTEGER,
        is_hidden INTEGER NOT NULL DEFAULT 0 CHECK (is_hidden IN (0, 1)),
        FOREIGN KEY (category_id) REFERENCES categories (id)
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS book_copies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'available'
            CHECK (status IN ('available', 'borrowed')),
        FOREIGN KEY (book_id) REFERENCES books (id)
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS borrow_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        copy_id INTEGER NOT NULL,
        reader_id INTEGER NOT NULL,
        borrow_date TEXT NOT NULL,
        due_date TEXT NOT NULL,
        return_date TEXT,
        FOREIGN KEY (copy_id) REFERENCES book_copies (id),
        FOREIGN KEY (reader_id) REFERENCES users (id)
    )''')

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS uq_active_borrow_per_copy
        ON borrow_records(copy_id)
        WHERE return_date IS NULL
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_books_category ON books(category_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_copies_status ON book_copies(status)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_borrow_due ON borrow_records(due_date)")

    cursor.execute("SELECT * FROM users WHERE username='admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                       ('admin', hash_password('123456'), 'librarian'))
        
    cursor.execute("SELECT * FROM users WHERE username='student'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                       ('student', hash_password('123456'), 'reader'))

    # Giữ tài khoản demo đăng nhập được khi CSDL cũ có hash không tương thích.
    for username, role in (('admin', 'librarian'), ('student', 'reader')):
        cursor.execute(
            "SELECT password_hash FROM users WHERE username=?",
            (username,),
        )
        row = cursor.fetchone()
        if row and not verify_password('123456', row[0]):
            cursor.execute(
                "UPDATE users SET password_hash=?, role=? WHERE username=?",
                (hash_password('123456'), role, username),
            )

    default_cats = ['Công nghệ thông tin', 'Kinh tế', 'Văn học', 'Kỹ năng sống', 'Khoa học']
    for cat in default_cats:
        cursor.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (cat,))

    cursor.execute("SELECT COUNT(*) FROM books")
    if cursor.fetchone()[0] == 0:
        seed_demo_data(cursor)
    
    conn.commit()
    conn.close()

def seed_demo_data(cursor):
    """Thêm sách, bản sao và một phiếu quá hạn để chạy thử ứng dụng."""
    demo_books = [
        ("9780131103627", "The C Programming Language", "Brian W. Kernighan", "Công nghệ thông tin", 3),
        ("9780135957059", "The Pragmatic Programmer", "David Thomas", "Công nghệ thông tin", 2),
        ("9786043300001", "Tuổi Trẻ Đáng Giá Bao Nhiêu", "Rosie Nguyễn", "Kỹ năng sống", 2),
        ("9786043300002", "Nhà Giả Kim", "Paulo Coelho", "Văn học", 1),
        ("9786043300003", "Từ Tốt đến Vĩ Đại", "Jim Collins", "Kinh tế", 2),
    ]

    for isbn, title, author, category_name, copy_count in demo_books:
        cursor.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
        category = cursor.fetchone()
        cursor.execute(
            "INSERT INTO books (isbn, title, author, category_id) VALUES (?, ?, ?, ?)",
            (isbn, title, author, category[0] if category else None),
        )
        book_id = cursor.lastrowid
        cursor.executemany(
            "INSERT INTO book_copies (book_id, status) VALUES (?, 'available')",
            [(book_id,) for _ in range(copy_count)],
        )

    cursor.execute("SELECT id FROM users WHERE username='student'")
    reader_id = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM book_copies WHERE status='available' LIMIT 1")
    borrowed_copy = cursor.fetchone()
    if borrowed_copy:
        today = datetime.now().date()
        borrow_date = (today - timedelta(days=12)).strftime("%Y-%m-%d")
        due_date = (today - timedelta(days=3)).strftime("%Y-%m-%d")
        cursor.execute(
            """INSERT INTO borrow_records
               (copy_id, reader_id, borrow_date, due_date, return_date)
               VALUES (?, ?, ?, ?, NULL)""",
            (borrowed_copy[0], reader_id, borrow_date, due_date),
        )
        cursor.execute("UPDATE book_copies SET status='borrowed' WHERE id=?", (borrowed_copy[0],))

def verify_login(username, password):
    """Trả về vai trò nếu tài khoản/mật khẩu đúng; ngược lại trả về None."""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash, role FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    conn.close()
    if user and verify_password(password, user[0]):
        return user[1]
    return None

def register_reader(username, password):
    """Kiểm tra dữ liệu rồi tạo tài khoản mới chỉ có quyền độc giả."""
    username = username.strip()
    password = password.strip()

    if not username or not password:
        raise ValueError("Vui lòng nhập đầy đủ tài khoản và mật khẩu.")
    if len(username) < 3:
        raise ValueError("Tài khoản phải có ít nhất 3 ký tự.")
    if len(password) < 6:
        raise ValueError("Mật khẩu phải có ít nhất 6 ký tự.")

    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'reader')",
            (username, hash_password(password)),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as exc:
        raise ValueError("Tài khoản đã tồn tại.") from exc
    finally:
        conn.close()

def create_borrow_record(reader_id, book_id, days):
    """Mượn một bản sao còn sẵn trong transaction để tránh mượn trùng."""
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "BEGIN IMMEDIATE"
        )
        cursor.execute(
            "SELECT id FROM book_copies WHERE book_id=? AND status='available' LIMIT 1",
            (book_id,),
        )
        copy = cursor.fetchone()
        if not copy:
            raise ValueError("Đầu sách này hiện không còn bản sao khả dụng.")

        today = datetime.now().date()
        borrow_date = today.strftime("%Y-%m-%d")
        due_date = (today + timedelta(days=days)).strftime("%Y-%m-%d")
        cursor.execute(
            """INSERT INTO borrow_records
               (copy_id, reader_id, borrow_date, due_date, return_date)
               VALUES (?, ?, ?, ?, NULL)""",
            (copy[0], reader_id, borrow_date, due_date),
        )
        cursor.execute("UPDATE book_copies SET status='borrowed' WHERE id=?", (copy[0],))
        conn.commit()
        return copy[0], due_date
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def return_borrow_record(record_id):
    """Ghi ngày trả và chuyển bản sao về trạng thái còn sẵn."""
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN IMMEDIATE")
        cursor.execute(
            "SELECT copy_id, return_date FROM borrow_records WHERE id=?",
            (record_id,),
        )
        record = cursor.fetchone()
        if not record:
            raise ValueError("Không tìm thấy phiếu mượn.")
        if record[1]:
            raise ValueError("Phiếu mượn đã được trả trước đó.")

        cursor.execute(
            "UPDATE borrow_records SET return_date=? WHERE id=?",
            (datetime.now().strftime("%Y-%m-%d"), record_id),
        )
        cursor.execute("UPDATE book_copies SET status='available' WHERE id=?", (record[0],))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def get_categories():
    """Lấy danh sách mã và tên thể loại để điền vào danh sách chọn trên giao diện."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM categories")
    rows = cursor.fetchall()
    conn.close()
    return rows
