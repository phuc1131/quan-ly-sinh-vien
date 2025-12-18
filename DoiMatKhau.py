from PyQt6 import QtWidgets, uic
from database import Database

class DoiMatKhau(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        # ★ TẢI FILE GIAO DIỆN .ui
        uic.loadUi("DoiMatKhau.ui", self)

        # ★ KẾT NỐI DATABASE
        self.db = Database()

        # ★ GÁN SỰ KIỆN CHO CÁC NÚT
        self.btnDoiMK.clicked.connect(self.doi_mat_khau)
        self.btnThoat.clicked.connect(self.close)

        # ★ THIẾT LẬP CHẾ ĐỘ PASSWORD CHO CÁC Ô NHẬP
        self.txtPassold.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        self.txtPassnew.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)

    # -------------------------------------------------------------
    # ★ CHỨC NĂNG 1: XỬ LÝ ĐỔI MẬT KHẨU
    # -------------------------------------------------------------
    def doi_mat_khau(self):
        """Xử lý chức năng đổi mật khẩu"""

        # ★ LẤY DỮ LIỆU NGƯỜI DÙNG NHẬP
        ten_dang_nhap = self.txtUser.text().strip()
        mat_khau_cu = self.txtPassold.text().strip()
        mat_khau_moi = self.txtPassnew.text().strip()

        # ---------------------------------------------------------
        # ★ KIỂM TRA NHẬP THIẾU
        # ---------------------------------------------------------
        if not all([ten_dang_nhap, mat_khau_cu, mat_khau_moi]):
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return

        # ---------------------------------------------------------
        # ★ KIỂM TRA MẬT KHẨU CŨ CÓ ĐÚNG KHÔNG
        # ---------------------------------------------------------
        query = "SELECT * FROM TaiKhoan WHERE ten_dang_nhap = ? AND mat_khau = ?"
        user = self.db.fetch_one(query, (ten_dang_nhap, mat_khau_cu))

        if user:
            # -----------------------------------------------------
            # ★ CẬP NHẬT MẬT KHẨU MỚI + LƯU MẬT KHẨU CŨ (nếu cần)
            # -----------------------------------------------------
            update_query = """
                UPDATE TaiKhoan 
                SET mat_khau = ?, mat_khau_cu = ?
                WHERE ten_dang_nhap = ?
            """
            self.db.execute_query(update_query, (mat_khau_moi, mat_khau_cu, ten_dang_nhap))

            QtWidgets.QMessageBox.information(self, "Thành công", "Đổi mật khẩu thành công!")
            self.close()

        else:
            # -----------------------------------------------------
            # ★ THÔNG BÁO SAI MẬT KHẨU HOẶC USERNAME
            # -----------------------------------------------------
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên đăng nhập hoặc mật khẩu hiện tại không đúng!")

# -------------------------------------------------------------
# ★ CHƯƠNG TRÌNH CHẠY CHÍNH
# -------------------------------------------------------------
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    window = DoiMatKhau()
    window.show()
    sys.exit(app.exec())
