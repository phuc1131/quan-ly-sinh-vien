import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox, QLabel
from database import Database


class TrangChuSinhVien(QtWidgets.QMainWindow):

    # ==========================
    # 1. KHỞI TẠO GIAO DIỆN
    # ==========================
    def __init__(self, ma_sv):
        super().__init__()

        ui_path = os.path.join(os.path.dirname(__file__),
                               "..", "GUI_SinhVien", "TrangChuSinhVien.ui")
        uic.loadUi(ui_path, self)

        self.ma_sv = ma_sv
        self.db = Database()

        # Label hiển thị "Xin chào"
        self.label_sv_info = QLabel(self.centralwidget)
        self.label_sv_info.setGeometry(10, 10, 350, 30)

        # Tải thông tin sinh viên
        self.load_thong_tin_sinh_vien()

        # Gán từng menu action → từng chức năng riêng
        self.mnHSCN.triggered.connect(self.hien_thi_ho_so)
        self.mnDangXuat.triggered.connect(self.dang_xuat)
        self.mnThoat.triggered.connect(self.close)
        self.mnDKMH.triggered.connect(self.mo_dang_ky_mon_hoc)
        self.mnDMH.triggered.connect(self.hien_thi_diem_mon)

    # ==========================
    # 2. HIỂN THỊ THÔNG TIN SINH VIÊN
    # ==========================
    def load_thong_tin_sinh_vien(self):
        """Lấy họ tên sinh viên đang đăng nhập và hiển thị"""
        try:
            query = "SELECT HoTen FROM SinhVien WHERE MaSV = ?"
            result = self.db.fetch_one(query, (self.ma_sv,))

            if result:
                ho_ten = result[0]
                self.label_sv_info.setText(f"Xin chào: {ho_ten} ({self.ma_sv})")
            else:
                self.label_sv_info.setText(f"Xin chào: {self.ma_sv} (Không tìm thấy thông tin)")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể tải thông tin sinh viên: {str(e)}")

    # ==========================
    # 3. CHỨC NĂNG HỒ SƠ CÁ NHÂN
    # ==========================
    def hien_thi_ho_so(self):
        """Mở cửa sổ hồ sơ cá nhân"""
        try:
            from HoSoCaNhan import HoSoCaNhan
            self.ho_so_window = HoSoCaNhan(self.ma_sv, "sinhvien", self)
            self.ho_so_window.show()
            self.hide()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể mở Hồ sơ cá nhân: {str(e)}")

    # ==========================
    # 4. CHỨC NĂNG ĐĂNG XUẤT
    # ==========================
    def dang_xuat(self):
        """Trở về màn hình đăng nhập"""
        try:
            from DangNhap import DangNhap
            self.login_window = DangNhap()
            self.login_window.show()
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể đăng xuất: {str(e)}")

    # ==========================
    # 5. CHỨC NĂNG ĐĂNG KÝ MÔN HỌC
    # ==========================
    def mo_dang_ky_mon_hoc(self):
        """Mở giao diện đăng ký môn học"""
        try:
            from SinhVien.DangKyMonHoc import DangKyMonHoc
            self.dang_ky_window = DangKyMonHoc(self.ma_sv, self)
            self.dang_ky_window.show()
            self.hide()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể mở Đăng ký môn học: {str(e)}")

    # ==========================
    # 6. CHỨC NĂNG XEM ĐIỂM
    # ==========================
    def hien_thi_diem_mon(self):
        """Mở giao diện xem điểm"""
        try:
            from SinhVien.DiemSinhVien import DiemSinhVien
            self.diem_window = DiemSinhVien(self.ma_sv, self)
            self.diem_window.show()
            self.hide()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể mở Điểm môn học: {str(e)}")


# ==========================
# CHẠY THỬ
# ==========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    ma_sv = input("Nhập mã sinh viên để kiểm tra: ")
    window = TrangChuSinhVien(ma_sv)
    window.show()
    sys.exit(app.exec())
