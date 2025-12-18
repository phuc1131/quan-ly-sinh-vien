import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox, QLabel
from database import Database


class TrangChuGiangVien(QtWidgets.QMainWindow):

    # =========================================================
    # 1. HÀM KHỞI TẠO — TẢI UI + THIẾT LẬP DỮ LIỆU BAN ĐẦU
    # =========================================================
    def __init__(self, ma_gv):
        super().__init__()
        try:
            # Load file UI từ thư mục GUI_GiangVien
            ui_path = os.path.join(os.path.dirname(__file__), "..", "GUI_GiangVien", "TrangGiangVien.ui")
            uic.loadUi(ui_path, self)
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể tải TrangGiangVien.ui: {str(e)}")
            return

        self.ma_gv = ma_gv
        self.db = Database()  # Kết nối CSDL

        # =====================================================
        # 2. HIỂN THỊ THÔNG TIN GIẢNG VIÊN TRÊN LABEL
        # =====================================================
        self.label_gv_info = QLabel(self.centralwidget)
        self.label_gv_info.setGeometry(10, 10, 300, 30)
        self.load_thong_tin_giang_vien()

        # =====================================================
        # 3. KẾT NỐI CÁC MENU ACTION VỚI HÀM TƯƠNG ỨNG
        # =====================================================
        self.mnHSCN.triggered.connect(self.hien_thi_ho_so)  # Menu Hồ sơ cá nhân
        self.mnDangXuat.triggered.connect(self.dang_xuat)  # Menu Đăng xuất
        self.mnThoat.triggered.connect(self.close)  # Menu Thoát
        self.mnNhapDiem.triggered.connect(self.mo_nhap_diem)  # Menu Nhập điểm
        self.mnThongKe.triggered.connect(self.quanly_thongke)  # Menu Thống kê điểm

    # =========================================================
    # 4. HIỂN THỊ THÔNG TIN GIẢNG VIÊN
    # =========================================================
    def load_thong_tin_giang_vien(self):
        """Hiển thị tên và mã giảng viên đang đăng nhập"""
        try:
            query = "SELECT HoTen FROM GiangVien WHERE MaGV = ?"
            giang_vien = self.db.fetch_one(query, (self.ma_gv,))

            if giang_vien:
                ho_ten = giang_vien[0]
                self.label_gv_info.setText(f"Xin chào: {ho_ten} ({self.ma_gv})")
            else:
                self.label_gv_info.setText(f"Xin chào: {self.ma_gv} (Không tìm thấy thông tin)")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải thông tin giảng viên: {str(e)}")

    # =========================================================
    # 5. HIỂN THỊ HỒ SƠ CÁ NHÂN
    # =========================================================
    def hien_thi_ho_so(self):
        """Mở cửa sổ Hồ sơ cá nhân"""
        try:
            from HoSoCaNhan import HoSoCaNhan
            self.ho_so_window = HoSoCaNhan(self.ma_gv, "giangvien", self)
            self.ho_so_window.show()
            self.hide()  # Ẩn TrangChuGiangVien khi mở cửa sổ Hồ sơ
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể mở Hồ sơ cá nhân: {str(e)}")

    # =========================================================
    # 6. ĐĂNG XUẤT
    # =========================================================
    def dang_xuat(self):
        """Đăng xuất về màn hình đăng nhập"""
        try:
            from DangNhap import DangNhap
            self.login_window = DangNhap()
            self.login_window.show()
            self.close()  # Đóng TrangChuGiangVien
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi đăng xuất: {str(e)}")

    # =========================================================
    # 7. MỞ CỬA SỔ NHẬP ĐIỂM
    # =========================================================
    def mo_nhap_diem(self):
        """Mở cửa sổ Nhập Điểm"""
        try:
            from GiangVien.NhapDiem import NhapDiem
            self.nhap_diem_window = NhapDiem(self.ma_gv, self)
            self.nhap_diem_window.show()
            self.hide()  # Ẩn TrangChuGiangVien
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể mở cửa sổ Nhập Điểm: {str(e)}")

    # =========================================================
    # 8. MỞ CỬA SỔ THỐNG KÊ ĐIỂM
    # =========================================================
    def quanly_thongke(self):
        """Mở cửa sổ Thống kê Điểm"""
        try:
            from GiangVien.ThongKeDiem import ThongKeDiem
            self.thong_ke_window = ThongKeDiem(self.ma_gv, self)
            self.thong_ke_window.show()
            self.hide()  # Ẩn TrangChuGiangVien
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể mở Thống kê điểm: {str(e)}")


# =========================================================
# 9. CHẠY CHƯƠNG TRÌNH ĐỘC LẬP (TEST)
# =========================================================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    ma_gv = input("Nhập mã giảng viên để kiểm tra: ")
    window = TrangChuGiangVien(ma_gv)
    window.show()
    sys.exit(app.exec())
