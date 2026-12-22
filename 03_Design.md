# 03_Design - Tai lieu thiet ke du an quan ly thu vien

## 1. Thong tin chung

- Du an: Quan ly thu vien
- Cong nghe: Python, Tkinter, SQLite
- Vai tro: Thu thu va doc gia
- He thong: Ung dung desktop

## 2. Use Case tong quat

```mermaid
flowchart LR
    ThuThu[Thu thu] --> FR01[Dang nhap va dang xuat]
    ThuThu --> FR02[Them sua an hien dau sach]
    ThuThu --> FR03[Quan ly ban sao sach]
    ThuThu --> FR05[Lap phieu muon]
    ThuThu --> FR06[Tra sach va xem sach qua han]

    DocGia[Doc gia] --> FR01
    DocGia --> FR04[Tim kiem va loc sach]
```

## 3. Mo ta Use Case

### UC01 - Dang nhap va phan quyen

- **Tac nhan:** Thu thu, doc gia.
- **Tien dieu kien:** Tai khoan da ton tai trong bang users.
- **Luong chinh:**
  1. Nguoi dung nhap username va mat khau.
  2. He thong bam mat khau va so sanh voi du lieu da luu.
  3. Neu hop le, he thong mo dashboard theo role.
  4. Neu sai, he thong hien thong bao va giu man hinh dang nhap.
- **Ket qua:** Nguoi dung truy cap dung chuc nang cua vai tro.

### UC02 - Quan ly dau sach

- **Tac nhan:** Thu thu.
- **Luong chinh:**
  1. Thu thu nhap ISBN, ten sach, tac gia va the loai.
  2. He thong kiem tra cac truong bat buoc va ISBN duy nhat.
  3. Thu thu co the sua thong tin hoac an/hien dau sach.
- **Nghiep vu:** Sach bi an khong hien trong danh sach tim kiem cua doc gia.

### UC03 - Quan ly ban sao

- **Tac nhan:** Thu thu.
- **Luong chinh:**
  1. Thu thu chon dau sach.
  2. Thu thu nhap so luong ban sao can them.
  3. He thong tao cac ban sao voi trang thai available.
- **Nghiep vu:** Tong so ban sao va so luong kha dung duoc cap nhat.

### UC04 - Tim kiem sach

- **Tac nhan:** Doc gia.
- **Luong chinh:**
  1. Nhap tu khoa theo ten sach hoac tac gia.
  2. Chon the loai hoac chon tat ca.
  3. He thong hien sach dang hieu luc kem so luong con san.

### UC05 - Lap phieu muon

- **Tac nhan:** Thu thu.
- **Tien dieu kien:** Doc gia va dau sach da ton tai.
- **Luong chinh:**
  1. Thu thu chon doc gia, dau sach va so ngay muon.
  2. He thong kiem tra so ngay la so duong.
  3. He thong mo khoa bang va chon mot ban sao available.
  4. He thong tao BorrowRecord va doi trang thai ban sao thanh borrowed.
  5. Neu khong con ban sao, hien thong bao Het sach.
- **Ket qua:** Phiếu duoc tao va mot ban sao khong con kha dung.

### UC06 - Tra sach va xem qua han

- **Tac nhan:** Thu thu.
- **Luong chinh:**
  1. Thu thu chon phiếu muon chua tra.
  2. Xac nhan tra sach.
  3. He thong ghi ngay tra va doi trang thai ban sao thanh available.
  4. He thong tach sach qua han khi ngay tra rong va due_date nho hon ngay hien tai.
- **Ket qua:** Kho duoc cap nhat va lich su luu trong BorrowRecord.

## 4. ERD

```mermaid
erDiagram
    USERS ||--o{ BORROW_RECORDS : "reader_id"
    CATEGORIES ||--o{ BOOKS : "category_id"
    BOOKS ||--o{ BOOK_COPIES : "book_id"
    BOOK_COPIES ||--o{ BORROW_RECORDS : "copy_id"

    USERS {
        integer id PK
        text username UK
        text password_hash
        text password_salt
        text role "librarian or reader"
    }

    CATEGORIES {
        integer id PK
        text name UK
    }

    BOOKS {
        integer id PK
        text isbn UK
        text title
        text author
        integer category_id FK
        integer is_hidden "0 or 1"
    }

    BOOK_COPIES {
        integer id PK
        integer book_id FK
        text status "available or borrowed"
    }

    BORROW_RECORDS {
        integer id PK
        integer copy_id FK
        integer reader_id FK
        text borrow_date
        text due_date
        text return_date "NULL if not returned"
    }
```

### Rang buoc ERD

- Moi Users co the chua nhieu BorrowRecord.
- Moi Category co the chua nhieu Book.
- Moi Book co the co nhieu BookCopy.
- Moi BookCopy chi duoc lien ket voi mot phiếu muon dang hoat dong.
- ISBN phai duy nhat.
- Username phai duy nhat.
- return_date = NULL khi sach dang duoc muon.
- Ban sao co trang thai available hoac borrowed.
- He thong bat foreign key va dung unique index cho copy_id co return_date NULL.

## 5. Flowchart nghiep vu muon sach

```mermaid
flowchart TD
    A[Thu thu chon Lap phieu muon] --> B[Chon doc gia va dau sach]
    B --> C[Nhap so ngay muon]
    C --> D{So ngay hop le?}
    D -->|Khong| E[Hien loi nhap lieu]
    E --> C
    D -->|Co| F[Mo transaction]
    F --> G[Tim ban sao available]
    G --> H{Co ban sao?}
    H -->|Khong| I[Rollback va hien Het sach]
    H -->|Co| J[Tao BorrowRecord]
    J --> K[Dat copy status = borrowed]
    K --> L[Commit transaction]
    L --> M[Hien ma ban sao va han tra]
```

## 6. Flowchart nghiep vu tra sach

```mermaid
flowchart TD
    A[Chon phiếu dang muon] --> B{Da tra truoc do?}
    B -->|Co| C[Hien thong bao da tra]
    B -->|Khong| D[Xac nhan tra sach]
    D -->|Khong| E[Khong thay doi du lieu]
    D -->|Co| F[Mo transaction]
    F --> G[Ghi return_date]
    G --> H[Dat copy status = available]
    H --> I[Commit va lam moi danh sach]
```

## 7. Mo ta giao dien

### 7.1 Man hinh dang nhap

- Cac truong: Tai khoan, Mat khau.
- Nut: Dang nhap.
- Thong bao: Sai tai khoan hoac mat khau.
- Sau dang nhap thanh cong, mo dashboard phu hop role.

### 7.2 Dashboard thu thu

Bao gom ba tab:

1. **Quan ly sach va ban sao**
   - Form nhap ISBN, ten sach, tac gia, the loai.
   - Nut them sach, cap nhat, an/hien, them ban sao.
   - Bang hien thi kha dung/tong so va trang thai.

2. **Lap phieu muon va tra sach**
   - Combobox doc gia va dau sach.
   - So ngay muon.
   - Bang lich su va trang thai phieu.
   - Nut ghi nhan tra sach.

3. **Thong ke qua han**
   - Danh sach phieu chua tra co due_date truoc ngay hien tai.
   - Hien ma phieu, doc gia, ma ban sao, sach, ngay muon, han tra va so ngay tre.

### 7.3 Dashboard doc gia

- Truong tu khoa.
- Bo loc the loai.
- Bang sach hien thi so ban con san.
- Nut dang xuat.

## 8. Du lieu mau

Tai khoan mau:

| Tai khoan | Mat khau | Vai tro |
|---|---|---|
| admin | 123456 | Thu thu |
| student | 123456 | Doc gia |

Du lieu mau gom nhieu dau sach o cac the loai IT, Van hoc, Kinh te va Ky nang song, kem cac ban sao va mot phieu qua han de doi chieu demo.

## 9. Kich ban trinh chieu

1. Dang nhap bang tai khoan thu thu.
2. Them mot dau sach moi va mot ban sao.
3. Dang nhap bang tai khoan doc gia va tim sach.
4. Tro lai tai khoan thu thu.
5. Lap phieu muon cho sinh vien.
6. Xem so ban con giam.
7. Tra sach va xem so ban tang lai.
8. Mo tab qua han va giai thich dieu kien due_date nho hon ngay hien tai.

## 10. Kiem tra thiet ke

| Ma | Test case | Ket qua mong doi |
|---|---|---|
| TC01 | Dang nhap sai mat khau | Tu choi va hien loi |
| TC02 | Them sach truong thieu | Hien canh bao |
| TC03 | Them ISBN trung | Hien loi ISBN ton tai |
| TC04 | Muon sach con ban sao | Tao phiếu va doi borrowed |
| TC05 | Muon sach het ban sao | Hien Het sach |
| TC06 | Tra sach | return_date duoc ghi va doi available |
| TC07 | Phieu qua han | Hien trong danh sach qua han |
| TC08 | Doc gia tim sach theo the loai | Chi hien sach phu hop va khong bi an |
