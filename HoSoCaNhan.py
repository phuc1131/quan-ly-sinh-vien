import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMainWindow, QMessageBox
from PyQt6.QtCore import QDate
from database import Database


class HoSoCaNhan(QMainWindow):
    def __init__(self, ten_dang_nhap, loai_tai_khoan, trang_chu_window=None):
        super().__init__()

        # =========================
        # 1. TẢI GIAO DIỆN UI
        # =========================
        try:
            uic.loadUi("HoSoCaNhan.ui", self)
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể tải HoSoCaNhan.ui: {str(e)}")
            return

        # =========================
        # 2. KHỞI TẠO GIÁ TRỊ BAN ĐẦU
        # =========================
        self.ten_dang_nhap = ten_dang_nhap      # Mã sinh viên hoặc giảng viên
        self.loai_tai_khoan = loai_tai_khoan    # "sinhvien" hoặc "giangvien"
        self.trang_chu_window = trang_chu_window
        self.db = Database()                    # Tạo kết nối database

        # =========================
        # 3. GÁN SỰ KIỆN CHO NÚT
        # =========================
        self.btnSua.clicked.connect(self.sua_thong_tin)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # =========================
        # 4. HIỂN THỊ THÔNG TIN BAN ĐẦU
        # =========================
        self.hien_thi_thong_tin()

    # =============================================================================
    # CHỨC NĂNG 1: QUAY LẠI TRANG CHỦ
    # =============================================================================
    def tro_ve_trang_chu(self):
        """Quay lại màn hình trước đó"""
        if self.trang_chu_window:
            self.trang_chu_window.show()
        self.close()

    # =============================================================================
    # CHỨC NĂNG 2: HIỂN THỊ THÔNG TIN CÁ NHÂN
    # =============================================================================
    def hien_thi_thong_tin(self):
        """Lấy thông tin từ database và hiển thị lên form"""
        try:
            # Chọn bảng dựa theo loại tài khoản
            if self.loai_tai_khoan == "sinhvien":
                query = """
                    SELECT HoTen, NgaySinh, DiaChi, SoDienThoai, Email
                    FROM SinhVien WHERE MaSV = ?
                """
            elif self.loai_tai_khoan == "giangvien":
                query = """
                    SELECT HoTen, NgaySinh, DiaChi, SoDienThoai, Email
                    FROM GiangVien WHERE MaGV = ?
                """
            else:
                QMessageBox.critical(self, "Lỗi", "Loại tài khoản không hợp lệ!")
                return

            # Truy vấn database
            thong_tin = self.db.fetch_one(query, (self.ten_dang_nhap,))

            if thong_tin:
                # Tách dữ liệu từ kết quả
                ho_ten, ngay_sinh, dia_chi, so_dien_thoai, email = thong_tin

                # Gán giá trị vào form
                self.txtTen.setText(ho_ten)

                # Xử lý ngày sinh (string hoặc datetime)
                if isinstance(ngay_sinh, str):
                    ngay_sinh_qdate = QDate.fromString(ngay_sinh, "yyyy-MM-dd")
                else:
                    ngay_sinh_qdate = QDate(ngay_sinh.year, ngay_sinh.month, ngay_sinh.day)

                self.dtNS.setDate(ngay_sinh_qdate)
                self.txtDC.setText(dia_chi or "")
                self.txtSDT.setText(so_dien_thoai or "")
                self.txtEmail.setText(email)

            else:
                QMessageBox.warning(self, "Cảnh báo", "Không tìm thấy thông tin cá nhân!")

        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi hiển thị thông tin: {str(e)}")

    # =============================================================================
    # CHỨC NĂNG 3: SỬA / CẬP NHẬT THÔNG TIN CÁ NHÂN
    # =============================================================================
    def sua_thong_tin(self):
        """Cập nhật thông tin cá nhân vào database"""
        try:
            # Lấy dữ liệu người dùng nhập
            ho_ten = self.txtTen.text().strip()
            ngay_sinh = self.dtNS.date().toString("yyyy-MM-dd")
            dia_chi = self.txtDC.text().strip()
            so_dien_thoai = self.txtSDT.text().strip()
            email = self.txtEmail.text().strip()

            # Kiểm tra dữ liệu bắt buộc
            if not ho_ten or not ngay_sinh or not email:
                QMessageBox.warning(self, "Cảnh báo", "Họ tên, ngày sinh và email không được để trống!")
                return

            # Kiểm tra email hợp lệ
            if "@" not in email or "." not in email:
                QMessageBox.warning(self, "Cảnh báo", "Email không hợp lệ!")
                return

            # Chọn bảng cập nhật
            if self.loai_tai_khoan == "sinhvien":
                query = """
                    UPDATE SinhVien
                    SET HoTen=?, NgaySinh=?, DiaChi=?, SoDienThoai=?, Email=?
                    WHERE MaSV=?
                """
            elif self.loai_tai_khoan == "giangvien":
                query = """
                    UPDATE GiangVien
                    SET HoTen=?, NgaySinh=?, DiaChi=?, SoDienThoai=?, Email=?
                    WHERE MaGV=?
                """
            else:
                QMessageBox.critical(self, "Lỗi", "Loại tài khoản không hợp lệ!")
                return

            params = (ho_ten, ngay_sinh, dia_chi, so_dien_thoai, email, self.ten_dang_nhap)

            # Gửi lệnh cập nhật
            if self.db.execute_query(query, params):
                QMessageBox.information(self, "Thành công", "Cập nhật thông tin cá nhân thành công!")
            else:
                QMessageBox.critical(self, "Lỗi", "Không thể cập nhật thông tin cá nhân!")

        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật thông tin: {str(e)}")

    # =============================================================================
    # CHỨC NĂNG 4: ĐÓNG CỬA SỔ & ĐÓNG DATABASE
    # =============================================================================
    def closeEvent(self, event):
        """Đóng database khi tắt cửa sổ"""
        try:
            self.db.close()
        except:
            pass
        event.accept()


# =============================================================================
# CHẠY CHƯƠNG TRÌNH
# =============================================================================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = HoSoCaNhan("SV001", "sinhvien")
    window.show()
    sys.exit(app.exec())
