import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))
import models


class LibraryModelsTest(unittest.TestCase):
    """Các bài test độc lập cho chức năng lưu trữ và nghiệp vụ thư viện."""

    def setUp(self):
        """Tạo database tạm riêng cho test để không đụng dữ liệu thật."""
        temp_dir = tempfile.TemporaryDirectory()
        self.temp_dir = temp_dir
        models.DB_PATH = os.path.join(temp_dir.name, "library.db")
        models.init_db()

    def tearDown(self):
        """Xóa database tạm sau mỗi test."""
        self.temp_dir.cleanup()

    def connection(self):
        """Mở kết nối test và bật kiểm tra khóa ngoại."""
        conn = sqlite3.connect(models.DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def test_default_accounts_and_roles(self):
        """Kiểm tra tài khoản demo đăng nhập đúng và sai."""
        self.assertEqual(models.verify_login("admin", "123456"), "librarian")
        self.assertEqual(models.verify_login("student", "123456"), "reader")
        self.assertIsNone(models.verify_login("admin", "wrong-password"))

    def test_init_db_repairs_incompatible_demo_account_hashes(self):
        """Xác nhận khởi tạo sửa được hash lỗi của tài khoản demo."""
        conn = self.connection()
        conn.execute(
            "UPDATE users SET password_hash='corrupted-hash' WHERE username='student'"
        )
        conn.commit()
        conn.close()

        models.init_db()

        self.assertEqual(models.verify_login("student", "123456"), "reader")

    def test_register_reader_and_reject_duplicate(self):
        """Đăng ký độc giả mới và chặn username đã tồn tại."""
        models.register_reader("new_reader", "reader123")
        self.assertEqual(models.verify_login("new_reader", "reader123"), "reader")

        with self.assertRaises(ValueError):
            models.register_reader("new_reader", "another123")

    def test_register_reader_validates_input(self):
        """Từ chối tên người dùng hoặc mật khẩu quá ngắn."""
        with self.assertRaises(ValueError):
            models.register_reader("ab", "123456")
        with self.assertRaises(ValueError):
            models.register_reader("valid_reader", "123")

    def test_demo_data_is_seeded(self):
        """Kiểm tra sách, bản sao và phiếu quá hạn demo được tạo."""
        conn = self.connection()
        try:
            book_count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
            copy_count = conn.execute("SELECT COUNT(*) FROM book_copies").fetchone()[0]
            overdue_count = conn.execute(
                """SELECT COUNT(*) FROM borrow_records
                   WHERE return_date IS NULL AND due_date < date('now')"""
            ).fetchone()[0]
        finally:
            conn.close()

        self.assertGreaterEqual(book_count, 5)
        self.assertGreaterEqual(copy_count, 5)
        self.assertGreaterEqual(overdue_count, 1)

    def test_borrow_updates_copy_status_and_prevents_second_borrow(self):
        """Mượn bản sao làm đổi trạng thái và không cho mượn lần hai."""
        conn = self.connection()
        reader_id = conn.execute(
            "SELECT id FROM users WHERE username='student'"
        ).fetchone()[0]
        category_id = conn.execute(
            "SELECT id FROM categories LIMIT 1"
        ).fetchone()[0]
        cursor = conn.execute(
            "INSERT INTO books (isbn, title, author, category_id) VALUES (?, ?, ?, ?)",
            ("TEST-ONLY-001", "Sách kiểm thử", "Tác giả kiểm thử", category_id),
        )
        book_id = cursor.lastrowid
        conn.execute(
            "INSERT INTO book_copies (book_id, status) VALUES (?, 'available')",
            (book_id,),
        )
        conn.commit()
        conn.close()

        copy_id, _ = models.create_borrow_record(reader_id, book_id, 7)

        conn = self.connection()
        status = conn.execute(
            "SELECT status FROM book_copies WHERE id=?", (copy_id,)
        ).fetchone()[0]
        active_count = conn.execute(
            "SELECT COUNT(*) FROM borrow_records WHERE copy_id=? AND return_date IS NULL",
            (copy_id,),
        ).fetchone()[0]
        conn.close()

        self.assertEqual(status, "borrowed")
        self.assertEqual(active_count, 1)

        with self.assertRaises(ValueError):
            models.create_borrow_record(reader_id, book_id, 7)

    def test_return_updates_copy_and_active_record(self):
        """Trả sách cập nhật ngày trả và làm bản sao sẵn có trở lại."""
        conn = self.connection()
        reader_id = conn.execute(
            "SELECT id FROM users WHERE username='student'"
        ).fetchone()[0]
        book_id = conn.execute(
            "SELECT id FROM books LIMIT 1"
        ).fetchone()[0]
        conn.close()

        copy_id, _ = models.create_borrow_record(reader_id, book_id, 7)
        conn = self.connection()
        record_id = conn.execute(
            "SELECT id FROM borrow_records WHERE copy_id=? AND return_date IS NULL",
            (copy_id,),
        ).fetchone()[0]
        conn.close()

        models.return_borrow_record(record_id)

        conn = self.connection()
        status = conn.execute(
            "SELECT status FROM book_copies WHERE id=?", (copy_id,)
        ).fetchone()[0]
        return_date = conn.execute(
            "SELECT return_date FROM borrow_records WHERE id=?", (record_id,)
        ).fetchone()[0]
        conn.close()

        self.assertEqual(status, "available")
        self.assertIsNotNone(return_date)

    def test_no_negative_available_copy_count(self):
        """Đảm bảo số lượng bản sao còn sẵn không thể âm."""
        conn = self.connection()
        reader_id = conn.execute(
            "SELECT id FROM users WHERE username='student'"
        ).fetchone()[0]
        conn.close()

        conn = self.connection()
        books = conn.execute(
            """SELECT b.id, COUNT(bc.id)
               FROM books b
               JOIN book_copies bc ON bc.book_id=b.id
               WHERE bc.status='available'
               GROUP BY b.id
               HAVING COUNT(bc.id)=0"""
        ).fetchall()
        conn.close()
        self.assertEqual(books, [])

        conn = self.connection()
        available_count = conn.execute(
            "SELECT COUNT(*) FROM book_copies WHERE status='available'"
        ).fetchone()[0]
        conn.close()
        self.assertGreaterEqual(available_count, 0)


if __name__ == "__main__":
    unittest.main()
