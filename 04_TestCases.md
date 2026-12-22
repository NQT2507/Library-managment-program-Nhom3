# Ho so kiem thu - Quan ly thu vien

## 1. Pham vi

Ho so kiem thu bao gom dang nhap, du lieu mau, phan quyen, muon tra sach, so ban kha dung va rang buoc CSDL.

## 2. Moi truong

- Windows
- Python 3.10+
- SQLite
- Chay bang: `python -m unittest discover -s tests -v`

## 3. Tai khoan kiem thu

| Tai khoan | Mat khau | Vai tro |
|---|---|---|
| admin | 123456 | Thu thu |
| student | 123456 | Doc gia |

## 4. Test cases

| Ma | Nhiep vu | Du lieu dau vao | Ket qua mong doi | Kiem tra tu dong |
|---|---|---|---|---|
| TC01 | Dang nhap dung | admin / 123456 | Mo dashboard thu thu | Co |
| TC02 | Dang nhap sai | admin / sai-mat-khau | Hien loi, khong mo dashboard | Co |
| TC03 | Khoi tao du lieu | Database moi | Co 2 tai khoan, 5 sach, 10 ban sao, 1 phieu qua han | Co |
| TC04 | Bao mat mat khau | Tai khoan admin | password_salt co gia tri; khong luu SHA-256 da biet | Co |
| TC05 | Lap phieu hop le | student, dau sach con ban, 7 ngay | Tao phieu; chuyen ban sao sang borrowed | Co |
| TC06 | Chan vai tro khong hop le | Reader goi thao tac muon | Tu choi bang PermissionError | Co |
| TC07 | Kiem tra ngay muon | 0 hoac -1 ngay | Tu choi, khong tao phieu | Co |
| TC08 | Tra sach | Chon phieu dang muon | Ghi return_date; chuyen ban sao sang available | Co |
| TC09 | Chan muon trung ban sao | Them phieu muon co cung copy_id va return_date NULL | CSDL tu choi bang unique index | Co |
| TC10 | Tim sach het ban | Dau sach khong con available | Khong lap phieu, thong bao Het sach | Kiem tra thu cong/Co the mo rong |
| TC11 | Tim sach theo tac gia/the loai | Tu khoa hoac the loai hop le | Chi hien sach phu hop, sach bi an khong hien | Thu cong |
| TC12 | Hien sach qua han | Ngay tra rong va due_date truoc hom nay | Xuat hien trong tab qua han | Thu cong |

## 5. Ket qua du kien

- Tat ca test co danh dau "Co" trong unittest phai PASS.
- CAC luong GUI test thu cong phai co anh minh hoa trong ho so demo.
