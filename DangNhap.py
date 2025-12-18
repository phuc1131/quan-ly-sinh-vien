import sys
from PyQt6 import QtWidgets, uic
from database import Database

class DangNhap(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        # ★ GIỮ THAM CHIẾU ĐẾN CÁC CỬA SỔ ĐỂ KHÔNG BỊ GARBAGE COLLECTOR XOÁ
        self.giang_vien_window = None
        self.sinh_vien_window = None
        self.main_window = None

        # ★ LOAD FILE GIAO DIỆN .ui
        uic.loadUi("DangNhap.ui", self)

        # ★ KẾT NỐI DATABASE
        self.db = Database()

        # ★ THIẾT LẬP CHẾ ĐỘ MẬT KHẨU CHO Ô NHẬP PASS
        self.txtPass.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)

        # ★ GÁN SỰ KIỆN CHO CÁC NÚT
        self.btnDangnhap.clicked.connect(self.dang_nhap)
        self.btnThoat.clicked.connect(self.close)
        self.btnDoimatkhau.clicked.connect(self.open_doi_mat_khau)

        # ★ THIẾT LẬP DANH SÁCH VỊ TRÍ ĐĂNG NHẬP
        self.cbbVitri.clear()
        self.cbbVitri.addItems(["admin", "giangvien", "sinhvien"])

    # -------------------------------------------------------------
    # ★ CHỨC NĂNG 1: MỞ CỬA SỔ ĐỔI MẬT KHẨU
    # -------------------------------------------------------------
    def open_doi_mat_khau(self):
        from DoiMatKhau import DoiMatKhau
        self.doi_mat_khau_window = DoiMatKhau()
        self.doi_mat_khau_window.show()

    # -------------------------------------------------------------
    # ★ CHỨC NĂNG 2: XỬ LÝ ĐĂNG NHẬP
    # -------------------------------------------------------------
    def dang_nhap(self):
        """Xử lý đăng nhập"""

        # Lấy dữ liệu người dùng nhập
        tai_khoan = self.txtUser.text().strip()
        mat_khau = self.txtPass.text().strip()
        vi_tri = self.cbbVitri.currentText().strip()

        # Kiểm tra nhập thiếu
        if not tai_khoan or not mat_khau:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return

        # Truy vấn kiểm tra tài khoản hợp lệ
        query = """
            SELECT * FROM TaiKhoan
            WHERE ten_dang_nhap = ? AND mat_khau = ? AND loai_tai_khoan = ?
        """
        user = self.db.fetch_one(query, (tai_khoan, mat_khau, vi_tri))

        # Nếu có tài khoản hợp lệ
        if user:
            QtWidgets.QMessageBox.information(self, "Thành công", "Đăng nhập thành công!")

            # Phân quyền theo vai trò
            if vi_tri == "sinhvien":
                self.open_sinh_vien_window(tai_khoan)
            elif vi_tri == "admin":
                self.open_quan_ly_window()
            elif vi_tri == "giangvien":
                self.open_giang_vien_window(tai_khoan)

        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tài khoản hoặc mật khẩu không chính xác!")

    # -------------------------------------------------------------
    # ★ CHỨC NĂNG 3: MỞ CỬA SỔ ADMIN + QUẢN LÝ
    # -------------------------------------------------------------
    def open_quan_ly_window(self):
        from Admin.TrangChuQuanLy import TrangChuQuanLy
        self.main_window = TrangChuQuanLy()
        self.main_window.show()
        self.close()  # Ẩn cửa sổ đăng nhập

    # -------------------------------------------------------------
    # ★ CHỨC NĂNG 4: MỞ CỬA SỔ SINH VIÊN
    # -------------------------------------------------------------
    def open_sinh_vien_window(self, ma_sv):
        from SinhVien.TrangChuSinhVien import TrangChuSinhVien
        self.sinh_vien_window = TrangChuSinhVien(ma_sv)
        self.sinh_vien_window.show()
        self.close()

    # -------------------------------------------------------------
    # ★ CHỨC NĂNG 5: MỞ CỬA SỔ GIẢNG VIÊN
    # -------------------------------------------------------------
    def open_giang_vien_window(self, ma_gv):
        from GiangVien.TrangChuGiangVien import TrangChuGiangVien
        self.giang_vien_window = TrangChuGiangVien(ma_gv)
        self.giang_vien_window.show()
        self.close()

# -------------------------------------------------------------
# ★ CHƯƠNG TRÌNH CHÍNH
# -------------------------------------------------------------
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DangNhap()
    window.show()
    sys.exit(app.exec())
