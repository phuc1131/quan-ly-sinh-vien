import sys
import os
from PyQt6 import QtWidgets, uic

# Lớp chính cho màn hình Trang Chủ của quản lý
class TrangChuQuanLy(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        # -----------------------------
        # Nạp giao diện .ui động
        # -----------------------------
        # Tính đường dẫn tuyệt đối đến file .ui trong thư mục ADMIN.GUI
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "TrangChuQuanLy.ui")
        uic.loadUi(ui_path, self)  # Load giao diện từ file .ui

        # -----------------------------
        # Gán sự kiện cho menu
        # -----------------------------
        # Menu Đăng xuất -> gọi phương thức dang_xuat
        self.mnDangXuat.triggered.connect(self.dang_xuat)
        # Menu Thoát -> đóng cửa sổ
        self.mnThoat.triggered.connect(self.close)

        # Các menu chức năng khác -> mở cửa sổ tương ứng
        self.mnQLTK.triggered.connect(self.quanly_taikhoan)
        self.mnSinhVien.triggered.connect(self.quanly_sinhvien)
        self.mnKhoa.triggered.connect(self.quanly_khoa)
        self.mnLop.triggered.connect(self.quanly_lop)
        self.mnGiangVien.triggered.connect(self.quanly_giangvien)
        self.mnMonHoc.triggered.connect(self.quanly_monhoc)
        self.mnPCGD.triggered.connect(self.quanly_pcdg)
        self.mnThongKe.triggered.connect(self.quanly_thongke)

        # -----------------------------
        # Khởi tạo biến lưu cửa sổ con
        # -----------------------------
        # Các biến này dùng để giữ tham chiếu tới các cửa sổ con
        # Khi mở cửa sổ con sẽ lưu vào biến này, tránh bị thu hồi bởi Garbage Collector
        self.qltk_window = None
        self.qlsv_window = None
        self.qlk_window = None
        self.qll_window = None
        self.qlgv_window = None
        self.qlmh_window = None
        self.qlpcdg_window = None
        self.thong_ke_window = None

    # -----------------------------
    # Xử lý đăng xuất
    # -----------------------------
    def dang_xuat(self):
        """
        Khi người dùng chọn đăng xuất:
        - Import màn hình đăng nhập
        - Hiển thị màn hình đăng nhập
        - Đóng cửa sổ Trang Chủ hiện tại
        """
        from DangNhap import DangNhap
        self.login_window = DangNhap()
        self.login_window.show()
        self.close()

    # -----------------------------
    # Các phương thức mở cửa sổ con
    # -----------------------------
    def quanly_taikhoan(self):
        """Mở giao diện Quản lý tài khoản"""
        from Admin.quanlytaikhoan import QLTK
        self.qltk_window = QLTK(self)  # Truyền self để cửa sổ con có thể gọi lại Trang Chủ
        self.qltk_window.show()
        self.hide()  # Ẩn cửa sổ Trang Chủ

    def quanly_sinhvien(self):
        """Mở giao diện Quản lý sinh viên"""
        from Admin.quanlysinhvien import QLSV
        self.qlsv_window = QLSV(self)
        self.qlsv_window.show()
        self.hide()

    def quanly_khoa(self):
        """Mở giao diện Quản lý khoa"""
        from Admin.quanlykhoa import QuanLyKhoa
        self.qlk_window = QuanLyKhoa(self)
        self.qlk_window.show()
        self.hide()

    def quanly_lop(self):
        """Mở giao diện Quản lý lớp"""
        from Admin.quanlylop import QuanLyLop
        self.qll_window = QuanLyLop(self)
        self.qll_window.show()
        self.hide()

    def quanly_giangvien(self):
        """Mở giao diện Quản lý giảng viên"""
        from Admin.quanlygiangvien import QLGV
        self.qlgv_window = QLGV(self)
        self.qlgv_window.show()
        self.hide()

    def quanly_monhoc(self):
        """Mở giao diện Quản lý môn học"""
        from Admin.quanlymonhoc import QLMH
        self.qlmh_window = QLMH(self)
        self.qlmh_window.show()
        self.hide()

    def quanly_pcdg(self):
        """Mở giao diện Phân công giảng dạy"""
        from Admin.phanconggiangday import PhanCongGiangDay
        self.qlpcdg_window = PhanCongGiangDay(self)
        self.qlpcdg_window.show()
        self.hide()

    def quanly_thongke(self):
        """Mở giao diện Thống kê số lượng"""
        from Admin.ThongKeSoLuong import ThongKeSoLuong
        self.thong_ke_window = ThongKeSoLuong(self)
        self.thong_ke_window.show()
        self.hide()

# -----------------------------
# Main: khởi chạy ứng dụng
# -----------------------------
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = TrangChuQuanLy()
    window.show()
    sys.exit(app.exec())
